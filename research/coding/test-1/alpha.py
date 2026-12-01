"""Agreement between the two coders: Krippendorff's alpha per item, and over all decisions.

    python3 research/coding/test-1/alpha.py

Reads answers/A and answers/B beside this file. Writes results.json and prints a table. The analysis is the one
set down in PLAN.md before any coding was done.
"""
from __future__ import annotations

import json
from pathlib import Path

import krippendorff
import numpy as np

HERE = Path(__file__).resolve().parent
YSN, YNA, YSNA, YS = ("yes", "no", "silent"), ("yes", "no", "na"), ("yes", "no", "silent", "na"), ("yes", "silent")
ITEMS = {"EM1": YSN, "EM2": YNA, "EM3": YNA, "EM4": YSN, "EM5": YSN, "EL1": YSN, "EL2": YS, "EL3": YSNA, "EL4": YS,
         "CO1": YS, "CO2": YSN, "CO3": YSNA, "CO4": YS, "PR1": YS, "PR2": YSN, "PR3": YS, "RI1": YS, "RI2": YS,
         "RI3": YS, "GR1": YS, "GR2": YS, "GR3": YS, "MO1": YS, "MO2": YS, "MO3": YS, "OW1": YSN, "OW2": YS,
         "OW3": YS, "WA1": YS, "WA2": YS, "WA3": YS, "AM1": YS, "AM2": YS}
CODE = {"yes": 0, "no": 1, "silent": 2, "na": 3}
BOOT, SEED, LINE = 2000, 20261201, 0.67


def alpha(a: np.ndarray, b: np.ndarray) -> float | None:
    """Nominal alpha for two coders. None when there is no variation at all (alpha is then not defined)."""
    if len(set(a.tolist()) | set(b.tolist())) < 2:
        return None
    return float(krippendorff.alpha(reliability_data=np.vstack([a, b]).astype(float), level_of_measurement="nominal"))


def interval(a: np.ndarray, b: np.ndarray, units: np.ndarray, rng) -> tuple[float | None, float | None, float]:
    """95% interval from resampling the texts (units gives each decision's text). Also the share of resamples
    in which alpha was not defined."""
    texts = np.unique(units)
    got, undefined = [], 0
    for _ in range(BOOT):
        pick = rng.choice(texts, size=len(texts), replace=True)
        idx = np.concatenate([np.flatnonzero(units == t) for t in pick])
        v = alpha(a[idx], b[idx])
        if v is None:
            undefined += 1
        else:
            got.append(v)
    if len(got) < BOOT * 0.5:
        return None, None, undefined / BOOT
    lo, hi = np.percentile(got, [2.5, 97.5])
    return float(lo), float(hi), undefined / BOOT


def main():
    ids = sorted(p.stem for p in (HERE / "answers" / "A").glob("*.json"))
    ans = {c: {i: json.loads((HERE / "answers" / c / f"{i}.json").read_text())["answers"] for i in ids} for c in "AB"}
    problems = [(c, i, k, ans[c][i].get(k, {}).get("code")) for c in "AB" for i in ids for k in ITEMS
                if ans[c][i].get(k, {}).get("code") not in ITEMS[k]]
    rng = np.random.default_rng(SEED)
    texts = np.arange(len(ids))
    rows, disagreements = [], []
    allA, allB, allU = [], [], []
    for k in ITEMS:
        a = np.array([CODE.get(ans["A"][i][k]["code"], 9) for i in ids])
        b = np.array([CODE.get(ans["B"][i][k]["code"], 9) for i in ids])
        allA.append(a), allB.append(b), allU.append(texts)
        v = alpha(a, b)
        lo, hi, undef = interval(a, b, texts, rng) if v is not None else (None, None, 1.0)
        ya, yb = (a == 0).astype(int), (b == 0).astype(int)
        vy = alpha(ya, yb)
        rows.append({"item": k, "agree": int((a == b).sum()), "alpha": v, "low": lo, "high": hi,
                     "undefined_share": undef, "alpha_yes_vs_rest": vy,
                     "codes_A": {c: int((a == n).sum()) for c, n in CODE.items() if (a == n).any()},
                     "codes_B": {c: int((b == n).sum()) for c, n in CODE.items() if (b == n).any()},
                     "verdict": ("no variation" if v is None else "below" if hi is not None and hi < LINE else
                                 "above" if lo is not None and lo >= LINE else "across")})
        for i in ids:
            x, y = ans["A"][i][k], ans["B"][i][k]
            if x["code"] != y["code"]:
                disagreements.append({"item": k, "text": i, "A": x, "B": y})
    A, B, U = np.concatenate(allA), np.concatenate(allB), np.concatenate(allU)
    pooled = {"decisions": int(len(A)), "agree": int((A == B).sum()), "alpha": alpha(A, B)}
    pooled["low"], pooled["high"], _ = interval(A, B, U, rng)
    yA, yB = (A == 0).astype(int), (B == 0).astype(int)
    pooled_yes = {"alpha": alpha(yA, yB)}
    pooled_yes["low"], pooled_yes["high"], _ = interval(yA, yB, U, rng)
    out = {"texts": ids, "items": rows, "pooled": pooled, "pooled_yes_vs_rest": pooled_yes,
           "invalid_codes": problems, "disagreements": disagreements,
           "krippendorff_package": krippendorff.__version__ if hasattr(krippendorff, "__version__") else "0.9.0",
           "bootstrap": BOOT, "seed": SEED}
    (HERE / "results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")

    def f(x):
        return "  n/a" if x is None else f"{x:5.2f}"
    print(f"{len(ids)} texts, {len(ITEMS)} items, invalid codes: {len(problems)}")
    print("item  agree  alpha   95% interval   yes/rest  verdict       A / B")
    for r in rows:
        print(f"{r['item']}   {r['agree']:2d}/10  {f(r['alpha'])}  [{f(r['low'])},{f(r['high'])}]  {f(r['alpha_yes_vs_rest'])}"
              f"    {r['verdict']:12s}  {r['codes_A']} / {r['codes_B']}")
    print(f"\nAll decisions: {pooled['agree']}/{pooled['decisions']} agree, alpha {f(pooled['alpha'])} "
          f"[{f(pooled['low'])},{f(pooled['high'])}]; yes against the rest: alpha {f(pooled_yes['alpha'])} "
          f"[{f(pooled_yes['low'])},{f(pooled_yes['high'])}]; disagreements: {len(disagreements)}")


if __name__ == "__main__":
    main()
