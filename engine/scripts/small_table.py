"""With one country governed, how much of the world's verdict comes from countries nobody governs?

    python3 engine/scripts/small_table.py        about three minutes

The scripted governments of France, Italy and Turkey each play alone in ten worlds. The world's gain counts every
country and is divided by the people governed in the match (decision 42), so with one seat a small change among
eight billion people is divided by a few tens of millions. The figures are quoted in docs/specs/first-test.md.
"""
from __future__ import annotations

import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "engine" / "src"), str(ROOT / "engine" / "scripts")]
import play_match  # noqa: E402
from world_engine import match  # noqa: E402
from world_engine.build import build_engine  # noqa: E402

WHO, WORLDS = ("FRA", "ITA", "TUR"), range(1, 11)


def main() -> None:
    engine, rows = build_engine(), []
    for who in WHO:
        for seed in WORLDS:
            r = match.play([match.Scripted(who, *play_match.SCRIPTED[who])], seed=seed, engine=engine)["result"]
            own, world = r["seats"][who], r["world"]
            rows.append((who, seed, own["gain"], world["gain"], own["verdict"], world["verdict"], own["outcome"]))
            print(f"{who} world {seed:>2}: own {own['gain']:+.2f} ({own['verdict']}), world {world['gain']:+.2f} "
                  f"({world['verdict']}), {own['outcome']}", flush=True)
    rest = sorted(abs(w - o) for _, _, o, w, *_ in rows)
    level = match.Rules().level
    print(f"\n{len(rows)} matches with one country governed.")
    print(f"The part of the world's gain that comes from countries nobody governs: {statistics.median(rest):.2f} in the "
          f"median, {rest[-1]:.2f} at most, above {level} in {sum(v > level for v in rest)}.")
    print(f"The world's verdict differs from the country's own in {sum(r[4] != r[5] for r in rows)}.")
    print(f"A country that was itself level or ahead lost through the rest of the world in "
          f"{sum(r[6] == 'lost' and r[4] != 'behind' for r in rows)}.")


if __name__ == "__main__":
    main()
