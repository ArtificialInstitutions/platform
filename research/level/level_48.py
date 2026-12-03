"""How far does luck alone move a country's score over a match of 48 years?

    python3 research/level/level_48.py research/level/results/level_48.json

The result card says a country ended above or below "the same country with nobody governing". The two worlds
share their luck only until something changes. This script measures what a change of no importance does: in each
world, eight countries raise education spending by 0.01% of GDP in the first year and do nothing else. Whatever
their score then differs by from the untouched world is luck, not policy. The score is the mean of good
life-years (life expectancy times life satisfaction / 10) over the years of the match, as in match.py.

The engine's rule (Rules.level = 0.15) was measured on 72 years with engine 0.1 (docs/reports/usual-course-2026-11.md).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
from world_engine.engine import ENGINE_VERSION as __version__  # noqa: E402
from world_engine.build import build_engine, build_world  # noqa: E402

NUDGE = {"policies": [{"block": "education", "setting": 0.01}]}
REAL = {"policies": [{"block": "education", "setting": 1.0}]}  # one real decision: 1% of GDP more for schools
GROUPS = (("USA", "CHN", "IND", "BRA", "NGA", "DEU", "IDN", "EGY"),
          ("ITA", "MAR", "IRN", "MEX", "ZAF", "JPN", "POL", "BGD"))
YEARS = (24, 48)


def run(engine, seed: int, who: tuple[str, ...], turn=NUDGE) -> np.ndarray:
    w = build_world(seed=seed, engine=engine, keep_snapshots=False)
    for c in who:
        w.submit(c, turn)
    out = []
    for _ in range(max(YEARS)):
        w.step()
        out.append(w.state["life_expectancy"] * w.state["life_satisfaction"] / 10.0)
    return np.array(out)


def main(out: Path, seeds=range(1, 11)):
    engine = build_engine()
    gaps = {y: [] for y in YEARS}
    real = {c: [] for g in GROUPS for c in g}
    for seed in seeds:
        base = run(engine, seed, ())
        index = build_world(seed=seed, engine=engine, keep_snapshots=False).state.index
        for group in GROUPS:
            got = run(engine, seed, group)
            for c in group:
                for y in YEARS:
                    gaps[y].append(float(got[:y, index[c]].mean() - base[:y, index[c]].mean()))
            got = run(engine, seed, group, REAL)
            for c in group:
                real[c].append(float(got[:48, index[c]].mean() - base[:48, index[c]].mean()))
    result = {"engine": __version__, "worlds": len(list(seeds)), "countries_per_world": 16,
              "change": "education spending up by 0.01% of GDP in the first year, nothing else",
              "absolute_gap_in_good_life_years": {
                  str(y): {"cases": len(g), "exactly_zero": int(np.sum(np.array(g) == 0)),
                           **{f"p{q}": round(float(np.percentile(np.abs(g), q)), 3) for q in (50, 80, 90, 95)},
                           "largest": round(float(np.max(np.abs(g))), 3)} for y, g in gaps.items()},
              "one_real_decision": {
                  "change": "education spending up by 1% of GDP in the first year and kept, nothing else; gain over 48 years",
                  "by_country_lowest_median_highest_over_the_worlds": {
                      c: [round(float(v), 3) for v in (np.min(g), np.median(g), np.max(g))] for c, g in real.items()},
                  "median_over_countries_of_the_spread_between_worlds": round(float(np.median(
                      [np.max(g) - np.min(g) for g in real.values()])), 3),
                  "countries_whose_gain_changes_sign_between_worlds": int(sum(
                      np.min(g) < 0 < np.max(g) for g in real.values()))}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
