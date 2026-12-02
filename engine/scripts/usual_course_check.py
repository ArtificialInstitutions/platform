"""Is every country's usual course believable? A check written after the first full test (Iran, 2 December 2026).

    python3 engine/scripts/usual_course_check.py [worlds] [report.md]

The usual course is the world with nobody governing. A match compares every government with it, so a usual course
that collapses or booms beyond anything in the record makes the comparison mean little. This script plays several
worlds with no government and sets the swings of income per person beside those of history (the project's panel,
1960 to 2019, countries of over a million people):

  - the change over 40 years, and how many countries halve;
  - the change over 20 years, and how many grow fivefold;
  - the countries that do either in most worlds: those are faults of the engine, not luck.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
from world_engine.build import build_engine, build_world  # noqa: E402

YEARS = 72
QUANTILES = (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)


def history() -> dict[int, np.ndarray]:
    """Log changes of income per person over 20 and 40 years, every window that starts in a year ending in 0 or 5."""
    d = pd.read_csv(ROOT / "science" / "data" / "panel.csv")
    d = d[(d.year >= 1960) & (d.year <= 2019) & (d.population > 1e6)].dropna(subset=["gdp_pc"])
    wide = np.log(d.pivot(index="year", columns="code", values="gdp_pc"))
    out = {}
    for span in (20, 40):
        rows = [wide.loc[y + span] - wide.loc[y] for y in wide.index if y % 5 == 0 and y + span in wide.index]
        out[span] = pd.concat(rows).dropna().to_numpy()
    return out


def simulate(engine, seed: int) -> tuple[list[str], np.ndarray, np.ndarray]:
    w = build_world(seed=seed, engine=engine, keep_snapshots=False)
    st = w.state
    big = st["population"] > 1e6
    rows = [np.log(st["gdp_pc"]).copy()]
    for _ in range(YEARS):
        w.step()
        rows.append(np.log(st["gdp_pc"]).copy())
    return list(st.countries), np.array(rows), big


def changes(logs: np.ndarray, span: int) -> np.ndarray:
    """Windows that start every five years, as in history."""
    return np.array([logs[t + span] - logs[t] for t in range(0, len(logs) - span, 5)])


def line(name: str, x: np.ndarray, span: int) -> str:
    q = " | ".join(f"{np.exp(v):.2f}" for v in np.quantile(x, QUANTILES))
    extra = f"{np.mean(x < np.log(0.5)):.1%}" if span == 40 else f"{np.mean(x > np.log(5.0)):.1%}"
    return f"| {name} | {q} | {extra} |"


def main(worlds: int = 8, out: str | None = None) -> str:
    engine = build_engine()
    hist = history()
    sims = [simulate(engine, 3000 + s) for s in range(worlds)]
    codes = sims[0][0]
    big = sims[0][2]
    text = ["# The usual course, checked against history", "",
            f"{worlds} worlds of {YEARS} years with nobody governing, beside 1960 to 2019. Income per person, as a "
            "multiple of its level at the start of each window. Countries of over a million people.", ""]
    flagged: dict[str, list[str]] = {}
    for span, label in ((40, "halve"), (20, "grow fivefold")):
        text += [f"## Over {span} years", "",
                 "| | 1% | 5% | 25% | middle | 75% | 95% | 99% | " + label + " |", "| --- " * 9 + "|",
                 line("History", hist[span], span)]
        sim = np.concatenate([changes(logs[:, big], span).ravel() for _, logs, _ in sims])
        text += [line("Engine", sim, span), ""]
        hit = np.zeros(len(codes))
        for _, logs, _ in sims:
            c = changes(logs, span)
            hit += (c < np.log(0.5)).any(axis=0) if span == 40 else (c > np.log(5.0)).any(axis=0)
        for i in np.flatnonzero((hit >= worlds * 0.6) & big):
            flagged.setdefault(codes[i], []).append(f"{label} in {int(hit[i])} of {worlds} worlds")
    text += ["## Countries that do it in most worlds", ""]
    text += [f"- {c}: {'; '.join(v)}" for c, v in sorted(flagged.items())] or ["None."]
    report = "\n".join(text) + "\n"
    if out:
        Path(out).write_text(report)
    return report


if __name__ == "__main__":
    print(main(int(sys.argv[1]) if len(sys.argv) > 1 else 8, sys.argv[2] if len(sys.argv) > 2 else None))
