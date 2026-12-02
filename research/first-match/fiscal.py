"""Where Italy's debt went in the first real match: the government's own programme against the engine's
automatic response.

    python3 research/first-match/fiscal.py research/first-match/results/fiscal.json

The engine's public finances have two parts (engine/src/world_engine/modules/society.py). "policy" is what the
government's programme raises minus what it spends. "own" is an automatic response estimated from how real
governments answered debt in the past: it runs a larger surplus the higher debt stands. The primary balance a
government is shown in its briefing is the sum of the two. This script plays the match again and writes the
two parts down year by year.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay  # noqa: E402  (puts the engine on the path)
from world_engine.build import build_engine, build_world  # noqa: E402


def run(turns: bool, seed: int = 2026, years: int = 72) -> list[dict]:
    w = build_world(seed=seed, engine=build_engine(), keep_snapshots=False)
    i = list(w.state.countries).index("ITA")
    rows = []
    for _ in range(years):
        if turns and replay.turn(w.year):
            w.submit("ITA", replay.turn(w.year))
        year = w.year
        w.step()
        st = w.state
        policy, total = float(st["fiscal_balance"][i]), float(st["primary_balance"][i])
        rows.append({"year": year, "debt": round(float(st["debt"][i]), 1), "programme": round(policy, 2),
                     "automatic": round(total - policy, 2), "primary_balance_shown": round(total, 2),
                     "in_crisis": bool(st["fiscal_crisis"][i] > 0), "income": round(float(st["gdp_pc"][i]))})
    return rows


if __name__ == "__main__":
    match_rows, usual = run(True), run(False)
    auto = np.array([r["automatic"] for r in match_rows])
    result = {
        "match": match_rows, "usual_course": usual,
        "summary": {
            "largest_automatic_surplus_percent_of_gdp": {"value": float(auto.max()), "year": match_rows[int(auto.argmax())]["year"]},
            "years_with_automatic_surplus_above_5_percent_of_gdp": int((auto > 5).sum()),
            "years_with_automatic_surplus_above_10_percent_of_gdp": int((auto > 10).sum()),
            "programme_deficit_summed_2026_2049": round(-sum(r["programme"] for r in match_rows if r["year"] <= 2049), 1),
            "automatic_surplus_summed_2026_2049": round(sum(r["automatic"] for r in match_rows if r["year"] <= 2049), 1),
            "debt_2025": 137.1, "debt_2049": next(r["debt"] for r in match_rows if r["year"] == 2049),
            "usual_course_largest_automatic_surplus": float(max(r["automatic"] for r in usual)),
            "usual_course_debt_range": [min(r["debt"] for r in usual), max(r["debt"] for r in usual)]}}
    Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["summary"], indent=1))
    for r in match_rows:
        if r["year"] % 4 == 2 or r["year"] in (2049, 2050, 2051, 2065, 2066, 2067, 2073):
            print(r)
