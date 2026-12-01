"""Read the trajectories written by morris_run.py and rank the factors.

    python3 research/sensitivity/morris_report.py <folder with run.t*.npz> [out folder]

Writes steps.csv (every step: trajectory, factor, direction, and the change of each output under each seed),
factors.csv (one row per factor) and summary.json. The tests and the rule for choosing sources are those of PLAN.md.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
sys.path.insert(0, str(ROOT / "science"))

import write_sources  # noqa: E402  (the main session's reader of citations; used, not changed)
from world_engine.build import build_engine, build_library  # noqa: E402

FDR, NULL_DRAWS, SEED = 0.05, 20000, 20261201
OUTPUTS = ("gain", "level")


def bh(p: np.ndarray, q: float) -> np.ndarray:
    """Benjamini and Hochberg: which of the p-values are rejected at false discovery rate q."""
    ok = np.isfinite(p)
    idx = np.flatnonzero(ok)
    order = idx[np.argsort(p[idx])]
    m = len(order)
    passed = np.zeros(len(p), bool)
    if m:
        thresh = q * np.arange(1, m + 1) / m
        below = np.flatnonzero(p[order] <= thresh)
        if len(below):
            passed[order[: below[-1] + 1]] = True
    return passed


def load(folder: Path):
    files = sorted(folder.glob("run.t*.npz"))
    steps, reseed, nudge, names, lib_version = [], [], [], None, None
    per_country = {}
    for f in files:
        z = np.load(f, allow_pickle=True)
        t = int(f.stem.split(".t")[1])
        path, names, lib_version = z["path"], [str(n) for n in z["names"]], str(z["library"])
        k = path.shape[1]
        y = {"level": z["level"].mean(axis=2), "gain": z["gain"].mean(axis=2)}       # (sets, seeds)
        yc = {"level": z["level"].mean(axis=1), "gain": z["gain"].mean(axis=1)}      # (sets, countries), seed mean
        for i in range(1, k + 1):
            d = path[i] - path[i - 1]
            f_i = int(np.argmax(np.abs(d)))
            sign = float(np.sign(d[f_i]))
            row = {"trajectory": t, "factor": f_i, "sign": sign}
            for o in OUTPUTS:
                row[o] = (y[o][i] - y[o][i - 1]) * sign                                # per seed
                per_country.setdefault((o, f_i), []).append(np.abs(yc[o][i] - yc[o][i - 1]).mean())
            steps.append(row)
        for j, kind in enumerate(z["extra_kind"]):
            d = {o: float(abs(y[o][k + 1 + j].mean() - y[o][0].mean())) for o in OUTPUTS}
            (reseed if kind == "reseed" else nudge).append(d)
    return files, names, lib_version, steps, reseed, nudge, per_country


def main(folder: Path, out: Path):
    files, names, lib_version, steps, reseed, nudge, per_country = load(folder)
    engine = build_engine()
    lib = build_library(engine)
    assert lib.version == lib_version, "the trajectories were run with another parameter library"
    k, r = len(names), len(files)
    rng = np.random.default_rng(SEED)
    rows = []
    for f_i, full in enumerate(names):
        kind, name = full.split(":", 1)
        members = [name] if kind == "parameter" else list(lib.joint[name].names)
        ps = [lib.parameters[m] for m in members]
        cites = sorted({c for p in ps for c in write_sources.citations_in(p.evidence)})
        row = {"factor": full, "kind": kind, "parameters": len(members),
               "grades": "/".join(sorted({p.grade.value for p in ps})), "studies": "; ".join(cites),
               "evidence": ps[0].evidence if kind == "parameter" else ps[0].evidence}
        mine = [s for s in steps if s["factor"] == f_i]
        for o in OUTPUTS:
            d = np.array([s[o] for s in mine])            # (trajectories, seeds)
            e, luck = d.mean(axis=1), (d[:, 0] - d[:, 1]) / 2.0
            mu, mustar, sd = float(e.mean()), float(np.abs(e).mean()), float(e.std(ddof=1)) if len(e) > 1 else 0.0
            if np.all(d == 0):
                p_dir = p_size = np.nan
            else:
                p_dir = float(stats.ttest_1samp(e, 0.0).pvalue) if sd > 0 else 0.0
                if np.all(luck == 0):
                    p_size = 0.0
                else:
                    null = np.abs(rng.choice(luck, size=(NULL_DRAWS, len(e)), replace=True)).mean(axis=1)
                    p_size = float((np.sum(null >= mustar) + 1) / (NULL_DRAWS + 1))
            row.update({f"{o}_mu": mu, f"{o}_mustar": mustar, f"{o}_sd": sd, f"{o}_luck": float(np.abs(luck).mean()),
                        f"{o}_p_direction": p_dir, f"{o}_p_size": p_size,
                        f"{o}_mustar_per_country": float(np.mean(per_country[(o, f_i)])),
                        f"{o}_half_a": float(np.abs(e[0::2]).mean()), f"{o}_half_b": float(np.abs(e[1::2]).mean())})
        rows.append(row)
    for o in OUTPUTS:
        p = np.array([[x[f"{o}_p_direction"], x[f"{o}_p_size"]] for x in rows])
        passed = bh(p.ravel(), FDR).reshape(p.shape)
        for x, ok, pv in zip(rows, passed, p):
            x[f"{o}_status"] = ("no effect in these worlds" if np.isnan(pv).all() else
                                "matters" if ok.any() else "not told apart from luck")
            x[f"{o}_by"] = "+".join(n for n, y in zip(("direction", "size"), ok) if y)

    # the rule for choosing the ten: go down the two lists in turn, gain first
    ranked = {o: [x["factor"] for x in sorted(rows, key=lambda x: -x[f"{o}_mustar"]) if x[f"{o}_status"] == "matters"]
              for o in OUTPUTS}
    by = {x["factor"]: x for x in rows}
    taken, chosen, passed_over = [], [], []
    queues = {o: list(v) for o, v in ranked.items()}
    turn = 0
    while len(chosen) < 10 and any(queues.values()):
        o = OUTPUTS[turn % 2]
        turn += 1
        while queues[o] and queues[o][0] in taken:
            queues[o].pop(0)
        if not queues[o]:
            continue
        f = queues[o].pop(0)
        taken.append(f)
        (chosen if by[f]["studies"] else passed_over).append({"factor": f, "from": o, "rank": ranked[o].index(f) + 1})

    def overlap(o):
        a = sorted(rows, key=lambda x: -x[f"{o}_half_a"])[:10]
        b = sorted(rows, key=lambda x: -x[f"{o}_half_b"])[:10]
        m = [x for x in rows if x[f"{o}_status"] == "matters"]
        rho = float(stats.spearmanr([x[f"{o}_half_a"] for x in m], [x[f"{o}_half_b"] for x in m]).statistic) if len(m) > 2 else None
        return {"top_ten_in_both_halves": len({x["factor"] for x in a} & {x["factor"] for x in b}),
                "rank_correlation_among_those_that_matter": rho}

    def shares(o):
        m = [x for x in rows if x[f"{o}_status"] == "matters"]
        total = sum(x[f"{o}_mustar"] for x in m) or 1.0
        g = {}
        for x in m:
            g[x["grades"]] = g.get(x["grades"], 0.0) + x[f"{o}_mustar"] / total
        return {key: round(v, 3) for key, v in sorted(g.items(), key=lambda kv: -kv[1])}

    summary = {"trajectories": r, "factors": k, "library": lib_version, "steps": len(steps),
               "reseed_mean_abs": {o: float(np.mean([d[o] for d in reseed])) for o in OUTPUTS},
               "nudge_mean_abs": {o: float(np.mean([d[o] for d in nudge])) for o in OUTPUTS},
               "nudge_exact_zero_share": {o: float(np.mean([d[o] == 0 for d in nudge])) for o in OUTPUTS},
               "status": {o: {s: sum(1 for x in rows if x[f"{o}_status"] == s) for s in
                              ("matters", "not told apart from luck", "no effect in these worlds")} for o in OUTPUTS},
               "split_half": {o: overlap(o) for o in OUTPUTS}, "share_of_mustar_by_grade": {o: shares(o) for o in OUTPUTS},
               "ranked": {o: ranked[o][:25] for o in OUTPUTS}, "chosen": chosen, "passed_over_no_study": passed_over}
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    cols = [c for c in rows[0] if c != "evidence"] + ["evidence"]
    with open(out / "factors.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for x in sorted(rows, key=lambda x: -x["gain_mustar"]):
            w.writerow({c: (f"{x[c]:.6g}" if isinstance(x[c], float) else x[c]) for c in cols})
    with open(out / "steps.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["trajectory", "factor", "direction", "gain_seed_1", "gain_seed_2", "level_seed_1", "level_seed_2"])
        for s in steps:
            w.writerow([s["trajectory"], names[s["factor"]], int(s["sign"]), *(f"{v:.6g}" for v in (*s["gain"], *s["level"]))])
    print(json.dumps({k2: v for k2, v in summary.items() if k2 not in ("ranked",)}, indent=1))
    for o in OUTPUTS:
        print(f"\n{o}: factors that matter, by mu*")
        for i, f in enumerate(ranked[o][:22], 1):
            x = by[f]
            print(f" {i:2d} {f:46s} mu* {x[f'{o}_mustar']:.4f} mu {x[f'{o}_mu']:+.4f} luck {x[f'{o}_luck']:.4f} "
                  f"per country {x[f'{o}_mustar_per_country']:.3f} [{x['grades']}] {x[f'{o}_by']} | {x['studies'][:70]}")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    main(folder, Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "results")
