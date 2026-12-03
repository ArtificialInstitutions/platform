"""How often would the paper's words be said of a country where nobody governs?

    python3 research/first-match/paper_words.py research/first-match/results/paper_words.json

The paper tells each term in words ("people grew clearly richer", "people can expect to live longer") by limits
the project chose (engine/src/world_engine/newspaper.py). This script takes worlds where nobody governs, cuts them
into terms of four years, and counts how often each word would be said. A word said of most terms in which nothing
was done tells a reader nothing about a government.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
from world_engine import newspaper as paper  # noqa: E402
from world_engine.build import build_engine, build_world  # noqa: E402


def main(out: Path, seeds=(2026, 1, 2), years=48):
    rows = []
    for seed in seeds:
        w = build_world(seed=seed, engine=build_engine(), keep_snapshots=False)
        keep = {k: [w.state[k].copy()] for k in ("gdp_pc", "debt", "life_satisfaction", "life_expectancy", "polyarchy")}
        for _ in range(years):
            w.step()
            for k in keep:
                keep[k].append(w.state[k].copy())
        a = {k: np.array(v) for k, v in keep.items()}
        for t in range(0, years, paper.TERM):
            z = t + paper.TERM
            rows.append(np.column_stack([(a["gdp_pc"][z] / a["gdp_pc"][t] - 1) * 100, a["debt"][z] - a["debt"][t],
                                         a["life_satisfaction"][z] - a["life_satisfaction"][t],
                                         a["life_expectancy"][z] - a["life_expectancy"][t],
                                         a["polyarchy"][z] - a["polyarchy"][t]]))
    x = np.vstack(rows)
    grew, debt, mood, life, free = x.T
    share = lambda m: round(100 * float(np.mean(m)), 1)  # noqa: E731
    words, prev = {}, np.inf
    for limit, text in paper.RICHER:
        words[text] = share((grew >= limit) & (grew < prev))
        prev = limit
    result = {"terms": int(len(x)), "worlds": len(seeds), "nobody_governs": True,
              "percent_of_terms_in_which_the_paper_would_say": {
                  **words,
                  "the public debt grew": share(debt > paper.DEBT_MOVED), "the public debt shrank": share(debt < -paper.DEBT_MOVED),
                  "people were happier with their lives": share(mood >= paper.MOOD_MOVED),
                  "people were less happy with their lives": share(mood <= -paper.MOOD_MOVED),
                  "People can expect to live longer.": share(life >= paper.LIFE_LONGER),
                  "People can expect to live less long.": share(life <= paper.LIFE_SHORTER),
                  "The country became more democratic.": share(free >= paper.FREER),
                  "The country became less democratic.": share(free <= -paper.FREER)},
              "a_term_with_nobody_governing_5th_50th_95th_percentile": {
                  name: [round(float(v), 2) for v in np.percentile(col, [5, 50, 95])]
                  for name, col in (("income, change in %", grew), ("public debt, points", debt),
                                    ("life satisfaction", mood), ("life expectancy, years", life),
                                    ("electoral democracy", free))}}
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
