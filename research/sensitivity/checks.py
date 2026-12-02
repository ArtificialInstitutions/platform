"""Checks behind the report docs/research/sensitivity-2026-12.md: each compares the engine with a source.

    python3 research/sensitivity/checks.py research/sensitivity/results/checks.json

Six checks, all on the library the screening used. None changes the engine.

1. crisis_path     What a debt crisis costs in the engine, year by year: the same world with and without
                   the cost (same seed), each country's first crisis, income with the cost against without.
2. corruption      What a full-strength anti-corruption agency does to life satisfaction in three countries
                   (same seed with and without it, mean over seeds).
3. democracy       The growth equation's own arithmetic: what a half-point rise in the democracy index does
                   to income at the high end of the range, after 25 and 72 years and in the end.
4. transitions     How far the democracy index moved, in logit points, in the transitions and breakdowns of
                   the project's own V-Dem panel.
5. world_growth    Growth of world income per person in the project's own panel: the worst years.
6. frontier        Growth of income per person in the United States and in the engine's frontier group
                   (the twenty richest countries of more than a million people) in the project's own panel,
                   with the group fixed as it was in 2000 and with the group taken afresh each year.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import morris_run as m  # noqa: E402
from world_engine.build import FIRST_YEAR  # noqa: E402
from world_engine.world import World  # noqa: E402

PANEL = HERE.parents[1] / "science" / "data" / "panel.csv"
YEARS = 72


def world(values, seed, turns=None):
    engine, lib, _ = m.setup()
    w = World(engine, m._state0.copy(), lib, seed=seed, start_year=FIRST_YEAR, params=dict(values), keep_snapshots=False)
    for c, t in (turns or {}).items():
        w.submit(c, t)
    return w


def crisis_path(seeds=range(1, 7)):
    _, lib, _ = m.setup()
    central = lib.central()
    free = dict(central, **{"public_finance.crisis_cost": 0.0})
    at = (1, 2, 3, 5, 8, 12)
    gaps = defaultdict(list)
    same_year = total = 0
    for seed in seeds:
        a, b = world(central, seed), world(free, seed)
        ya, yb, ca, cb = [], [], [], []
        for _ in range(YEARS):
            a.step(), b.step()
            ya.append(a.state["gdp_pc"].copy()), yb.append(b.state["gdp_pc"].copy())
            ca.append(a.state["fiscal_crisis"] == 3.0), cb.append(b.state["fiscal_crisis"] == 3.0)
        ya, yb, ca, cb = map(np.array, (ya, yb, ca, cb))
        for i in range(ya.shape[1]):
            starts = np.flatnonzero(ca[:, i])
            if not len(starts):
                continue
            t0 = int(starts[0])
            other = np.flatnonzero(cb[:, i])
            total += 1
            if not len(other) or int(other[0]) != t0:  # the two worlds had drifted apart before this crisis
                continue
            same_year += 1
            for k in at:
                if t0 + k < YEARS and not cb[t0 + 1:t0 + k + 1, i].any() and not ca[t0 + 1:t0 + k + 1, i].any():
                    gaps[k].append(float(np.log(ya[t0 + k, i] / yb[t0 + k, i])))
    return {"cost_per_crisis_year": central["public_finance.crisis_cost"], "seeds": len(list(seeds)),
            "first_crises": total, "starting_in_the_same_year_in_both_worlds": same_year,
            "income_against_no_cost_percent": {f"+{k}": {"crises": len(v), "mean": round(100 * float(np.expm1(np.mean(v))), 1),
                                                           "median": round(100 * float(np.expm1(np.median(v))), 1)}
                                                for k, v in sorted(gaps.items())}}


def corruption(countries=("EGY", "NGA", "ITA"), seeds=range(1, 9)):
    _, lib, _ = m.setup()
    central = lib.central()
    at = (10, 20, 40)
    out = {c: {k: {"corruption": [], "life_satisfaction": [], "income_log": []} for k in at} for c in countries}
    for seed in seeds:
        runs = {None: world(central, seed)}
        for c in countries:
            runs[c] = world(central, seed, {c: {"policies": [{"block": "anti_corruption", "setting": 1.0}]}})
        idx = {c: list(runs[None].state.countries).index(c) for c in countries}
        for year in range(1, max(at) + 1):
            for w in runs.values():
                w.step()
            if year in at:
                base = runs[None].state
                for c in countries:
                    st, i = runs[c].state, idx[c]
                    out[c][year]["corruption"].append(float(st["political_corruption"][i] - base["political_corruption"][i]))
                    out[c][year]["life_satisfaction"].append(float(st["life_satisfaction"][i] - base["life_satisfaction"][i]))
                    out[c][year]["income_log"].append(float(np.log(st["gdp_pc"][i] / base["gdp_pc"][i])))
    return {"coefficient_on_corruption": central["wellbeing.satisfaction_corruption"], "seeds": len(list(seeds)),
            "change_against_no_agency": {c: {f"+{k}": {name: round(float(np.mean(v)), 3) for name, v in d.items()}
                                             for k, d in per.items()} for c, per in out.items()}}


def democracy():
    _, lib, _ = m.setup()
    p = lib.central()
    speed = -p["economy.convergence"]
    high = lib.parameters["economy.democracy_effect"].high
    target = high * 0.5 / speed  # log points, in the end, for half a point of the index
    after = {t: target * (1 - (1 - speed) ** t) for t in (25, 72)}
    return {"effect_high_end_per_year_per_index_point": high, "convergence_per_year": round(speed, 4),
            "half_point_rise_percent": {"after 25 years": round(100 * np.expm1(after[25]), 1),
                                        "after 72 years": round(100 * np.expm1(after[72]), 1),
                                        "in the end": round(100 * np.expm1(target), 1)},
            "note": "momentum left out; the paper's own figures are 16.9% after 25 years and 21.24% in the end"}


def panel():
    rows = defaultdict(dict)
    with open(PANEL, newline="") as f:
        for r in csv.DictReader(f):
            rows[r["code"]][int(r["year"])] = r
    return rows


def _num(r, key):
    v = r.get(key, "") if r else ""
    return float(v) if v not in ("", "nan") else np.nan


def transitions(rows, window=4):
    logit = lambda x: np.log(x / (1 - x))  # noqa: E731
    up, down = [], []
    for code, by in rows.items():
        years = sorted(y for y in by if y >= 1950 and not np.isnan(_num(by[y], "polyarchy")))
        last_up = last_down = -99
        for y in years:
            if y + window not in by:
                continue
            a, b = _num(by[y], "polyarchy"), _num(by[y + window], "polyarchy")
            if np.isnan(b):
                continue
            if a <= 0.2 and b >= 0.5 and y - last_up > window:
                up.append(float(logit(b) - logit(a))),
                last_up = y
            if a >= 0.5 and b <= 0.2 and y - last_down > window:
                down.append(float(logit(b) - logit(a)))
                last_down = y
    q = lambda v: [round(float(x), 2) for x in np.percentile(v, [25, 50, 75])]  # noqa: E731
    return {"rule": f"index at most 0.2 to at least 0.5 over {window} years, and the reverse; 1950 onwards",
            "transitions": len(up), "logit_change_quartiles": q(up),
            "breakdowns": len(down), "logit_change_quartiles_breakdowns": q(down),
            "the_text_example_0.1_to_0.7": round(float(logit(0.7) - logit(0.1)), 2)}


def world_growth(rows, first=1960, last=2022):
    full = [c for c, by in rows.items()
            if all(not np.isnan(_num(by.get(y), "gdp_pc")) and not np.isnan(_num(by.get(y), "population"))
                   for y in range(first, last + 1))]
    level = {y: sum(_num(rows[c][y], "gdp_pc") * _num(rows[c][y], "population") for c in full)
             / sum(_num(rows[c][y], "population") for c in full) for y in range(first, last + 1)}
    g = {y: 100 * (level[y] / level[y - 1] - 1) for y in range(first + 1, last + 1)}
    v = np.array(list(g.values()))
    worst = sorted(g.items(), key=lambda kv: kv[1])[:8]
    return {"countries_with_every_year": len(full), "years": f"{first + 1}-{last}", "mean": round(float(v.mean()), 2),
            "sd": round(float(v.std(ddof=1)), 2), "worst_years": [[y, round(x, 1)] for y, x in worst],
            "years_at_least_2_points_below_the_mean": int((v <= v.mean() - 2.0).sum()),
            "years_below_zero": int((v < 0).sum())}


def frontier(rows):
    def rate(code, a, b):
        return 100 * ((_num(rows[code][b], "gdp_pc") / _num(rows[code][a], "gdp_pc")) ** (1 / (b - a)) - 1)

    def group(a, b, n=20):
        ok = [c for c, by in rows.items() if a in by and b in by and _num(by[a], "population") > 1e6
              and not np.isnan(_num(by[a], "gdp_pc")) and not np.isnan(_num(by[b], "gdp_pc"))]
        top = sorted(ok, key=lambda c: -_num(rows[c][a], "gdp_pc"))[:n]
        return {"countries": sorted(top),
                "mean_log_growth": round(100 * float(np.mean([np.log(_num(rows[c][b], "gdp_pc") / _num(rows[c][a], "gdp_pc"))
                                                             for c in top])) / (b - a), 2)}
    def level(y, n=20):  # as the engine sets its frontier at the start: mean log income of the richest twenty that year
        ok = [_num(by[y], "gdp_pc") for by in rows.values()
              if y in by and _num(by[y], "population") > 1e6 and not np.isnan(_num(by[y], "gdp_pc"))]
        return float(np.mean(np.log(sorted(ok)[-n:])))

    return {"united_states_percent_a_year": {"1950-2000": round(rate("USA", 1950, 2000), 2),
                                             "2000-2019": round(rate("USA", 2000, 2019), 2),
                                             "2000-2022": round(rate("USA", 2000, 2022), 2)},
            "twenty_richest_in_2000_percent_a_year_2000-2019": group(2000, 2019),
            "twenty_richest_of_each_year_percent_a_year": {
                f"{a}-{b}": round(100 * (level(b) - level(a)) / (b - a), 2)
                for a, b in ((1950, 2000), (2000, 2019), (2000, 2022))}}


def main(out: Path):
    rows = panel()
    result = {"library": m.setup()[1].version if hasattr(m.setup()[1], "version") else None}
    for name, check in (("democracy", democracy), ("transitions", lambda: transitions(rows)),
                        ("world_growth", lambda: world_growth(rows)), ("frontier", lambda: frontier(rows)),
                        ("crisis_path", crisis_path), ("corruption", corruption)):
        try:  # a check written for an earlier engine says so and does not stop the others
            result[name] = check()
        except Exception as e:
            result[name] = {"not_run_on_this_engine": f"{type(e).__name__}: {e}"}
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
