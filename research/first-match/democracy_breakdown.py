"""How often does a rich democracy stop being one, in the engine and in history?

    python3 research/first-match/democracy_breakdown.py research/first-match/results/democracy_breakdown.json

In the first real match Italy's electoral democracy index fell from 0.75 to 0.23 in 2027. Nobody did it: the
engine drew it. This script counts how often that happens.

Engine: the usual course (nobody governs), 72 years, seed 2026 and seeds 1 to 30. A rich democracy is a country
with an index of at least 0.7 and an income per person of at least 20,000 dollars in 2025.
History: the project's own panel (V-Dem, Maddison), 1950 to 2024, the same two conditions in the year before.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sensitivity"))
import morris_run as m  # noqa: E402
from world_engine.build import FIRST_YEAR  # noqa: E402
from world_engine.world import World  # noqa: E402

PANEL = HERE.parents[1] / "science" / "data" / "panel.csv"
HIGH, RICH, FALL = 0.7, 20000.0, 0.5


def engine(seeds=(2026, *range(1, 31)), years=72):
    eng, lib, _ = m.setup()
    central = lib.central()
    out, falls_by_seed, big = [], {}, 0
    country_years = 0
    for seed in seeds:
        w = World(eng, m._state0.copy(), lib, seed=seed, start_year=FIRST_YEAR, params=dict(central), keep_snapshots=False)
        st = w.state
        names = list(st.countries)
        rich = (st["polyarchy"] >= HIGH) & (st["gdp_pc"] >= RICH)
        fell = np.zeros(len(names), bool)
        prev = st["polyarchy"].copy()
        first = {}
        for t in range(years):
            w.step()
            now = w.state["polyarchy"]
            ok = rich & (prev >= HIGH)
            country_years += int(ok.sum())
            drop = ok & (now < FALL)
            big += int(drop.sum())
            for i in np.flatnonzero(drop & ~fell):
                first[names[i]] = (2026 + t, round(float(prev[i]), 3), round(float(now[i]), 3))
            fell |= rich & (now < FALL)
            prev = now.copy()
        falls_by_seed[seed] = {"rich_democracies": int(rich.sum()), "fell_below_half_at_least_once": int(fell.sum()),
                               "one_year_falls_from_0.7_to_below_0.5": first}
        out.append(fell.sum() / rich.sum())
    return {"seeds": len(list(seeds)), "years": years,
            "share_of_rich_democracies_that_fall_below_half_within_the_match": {
                "mean": round(float(np.mean(out)), 3), "lowest_seed": round(float(np.min(out)), 3),
                "highest_seed": round(float(np.max(out)), 3)},
            "country_years_at_risk": country_years, "one_year_falls_from_at_least_0.7_to_below_0.5": big,
            "per_1000_country_years": round(1000 * big / country_years, 2),
            "seed_2026": falls_by_seed[2026]}


def history():
    rows = defaultdict(dict)
    with open(PANEL, newline="") as f:
        for r in csv.DictReader(f):
            try:
                rows[r["code"]][int(r["year"])] = (float(r["polyarchy"]), float(r["gdp_pc"]) if r["gdp_pc"] else np.nan)
            except ValueError:
                continue
    at_risk = at_risk_any_income = 0
    falls, falls_any = [], []
    for code, by in rows.items():
        for y, (p, g) in by.items():
            if y < 1950 or y + 1 not in by or p < HIGH:
                continue
            nxt = by[y + 1][0]
            at_risk_any_income += 1
            if nxt < FALL:
                falls_any.append([code, y + 1, round(p, 3), round(nxt, 3), None if np.isnan(g) else round(g)])
            if not np.isnan(g) and g >= RICH:
                at_risk += 1
                if nxt < FALL:
                    falls.append([code, y + 1, round(p, 3), round(nxt, 3), round(g)])
    return {"years": "1950-2024", "rich_democracy_country_years": at_risk, "one_year_falls_below_half": falls,
            "per_1000_country_years": round(1000 * len(falls) / at_risk, 2),
            "any_income": {"country_years_with_index_at_least_0.7": at_risk_any_income,
                           "one_year_falls_below_half": falls_any,
                           "per_1000_country_years": round(1000 * len(falls_any) / at_risk_any_income, 2)}}


if __name__ == "__main__":
    result = {"definition": {"index_at_least": HIGH, "income_per_person_at_least": RICH, "falls_below": FALL},
              "history": history(), "engine": engine()}
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
