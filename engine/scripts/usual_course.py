"""Does a government beat the usual course? A check on a possible win rule, written for the owner.

    python3 scripts/usual_course.py [worlds] [report.md]

Each world is played twice with the same seed, so with the same luck. In one, the eight scripted governments of
the demonstration match act every year. In the other, no country changes any policy: the usual course. The
difference in good life-years (life expectancy times life satisfaction from 0 to 1) is what those governments
added or took away.

A third run measures luck. In it each of the eight countries makes one change of no importance in the first
year (education spending up by 0.01% of GDP) and nothing else. Whatever gain or loss follows is not the policy:
it is the country's luck coming apart from its usual course once anything at all has changed.

No AI has played. Each government is one fixed rule, so this says what the measure does, not what works.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import demo_match as d  # noqa: E402
from world_engine.build import build_engine, build_world  # noqa: E402

YEARS, SPANS = 100, (24, 48, 72, 100)
MATCH = 72      # the years a match counts: 48 of government and 24 after
AHEAD = 0.005   # a gain smaller than this counts as no difference
NUDGE = {"policies": [{"block": "education", "setting": 0.01}]}


def century(engine, seed: int, who: str) -> dict[str, np.ndarray]:
    """Good life-years of the eight countries, year by year. who: "governments", "nobody" or "nudge"."""
    w = build_world(seed=seed, engine=engine, keep_snapshots=False)
    st = w.state
    idx = {c: st.index[c] for c in d.GOVERNMENTS}
    memory = {c: {} for c in d.GOVERNMENTS}
    out = {c: [] for c in idx}
    for c in idx if who == "nudge" else ():
        w.submit(c, NUDGE)
    for _ in range(YEARS):
        if who == "governments":
            for c, (_, _, rule) in d.GOVERNMENTS.items():
                turn = rule(w.year, {f: float(st[f][idx[c]]) for f in d.VIEW}, memory[c])
                if turn and (turn.get("policies") or turn.get("ideas")):
                    w.submit(c, turn)
        w.step()
        for c, i in idx.items():
            out[c].append(float(st["life_expectancy"][i] * st["life_satisfaction"][i] / 10.0))
    return {c: np.array(v) for c, v in out.items()}


def report(worlds: int) -> str:
    engine = build_engine()
    gain, usual, luck = ({c: [] for c in d.GOVERNMENTS} for _ in range(3))
    for seed in range(1, worlds + 1):
        a, b, n = (century(engine, seed, who) for who in ("governments", "nobody", "nudge"))
        for c in a:
            gain[c].append(a[c] - b[c])
            usual[c].append(b[c])
            luck[c].append(float((n[c] - b[c])[:MATCH].mean()))
    gain = {c: np.array(v) for c, v in gain.items()}
    lucky = np.abs(np.array([luck[c] for c in d.GOVERNMENTS]).ravel())
    within = {q: float(np.percentile(lucky, q)) for q in (50, 80, 90, 95)}
    beyond = {c: float(np.mean(np.abs(gain[c][:, :MATCH].mean(axis=1)) > within[90]) * 100) for c in d.GOVERNMENTS}
    acting = [c for c in d.GOVERNMENTS if c != "GRC"]

    def cell(c, span):
        g = gain[c][:, :span].mean(axis=1)
        return f"{np.median(g):+.2f} ({np.mean(g > AHEAD) * 100:.0f}%)"

    def flips(span):
        return np.mean([np.sign(gain[c][:, :span].mean(axis=1)) != np.sign(gain[c].mean(axis=1)) for c in acting]) * 100

    level = {c: float(np.median(np.array(usual[c])[:, :48].mean(axis=1))) for c in d.GOVERNMENTS}
    low, high = min(level, key=level.get), max(level, key=level.get)
    biggest = max(abs(float(np.median(gain[c][:, :48].mean(axis=1)))) for c in acting)
    lines = [
        "# Does a government beat the usual course?",
        "",
        "A check on a possible win rule, for the owner. Written by `engine/scripts/usual_course.py`.",
        "",
        f"{worlds} worlds, each played twice with the same seed and so the same luck. In one, the eight scripted "
        "governments of the demonstration match act every year. In the other no country changes any policy: the "
        "usual course. The gain is the difference in good life-years, averaged over the first 24, 48, 72 and 100 "
        "years. A match counts 72: 48 of government and 24 after.",
        "",
        f"Engine `{engine.signature}`. No AI has played and each government is one fixed rule: this shows what the "
        "measure does, not which policies work.",
        "",
        "| Country | Scripted government | 24 years | 48 years | 72 years | 100 years | Beyond luck at 72 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        *(f"| {c} | {d.GOVERNMENTS[c][0]} | {cell(c, 24)} | {cell(c, 48)} | {cell(c, 72)} | {cell(c, 100)} | "
          f"{beyond[c]:.0f}% |" for c in d.GOVERNMENTS),
        "",
        "Median gain in good life-years; in brackets, the share of worlds in which the country ended ahead of its "
        "usual course. Last column: the share of worlds in which the gain or loss over 72 years was larger than "
        f"luck alone gives in nine cases of ten ({within[90]:.2f}, see below).",
        "",
        "## How much of a gain is luck",
        "",
        "The usual course has the same seed, but the same luck only until something changes. Once a government "
        "acts, its country's path separates from the usual course: chance events that depend on the state of the "
        "country (a coup, an opening, a crisis) fall differently. To measure this, each country made one change "
        f"of no importance in {worlds} worlds: education spending up by 0.01% of GDP in the first year, nothing "
        "after. Over 72 years the gain or loss that followed, in good life-years, was below "
        f"{max(within[50], 0.01):.2f} in half the cases, below {within[80]:.2f} in 80%, below {within[90]:.2f} in 90% and "
        f"below {within[95]:.2f} in 95% ({len(lucky)} cases; the largest was {lucky.max():.2f}).",
        "",
        "A government that changes more separates sooner, so for a real programme this is the least luck to "
        "expect, not the most. One match cannot tell a good government from a lucky one unless the gain is large; "
        "a ranking needs the same government in many worlds.",
        "",
        "## What it shows",
        "",
        f"- **The starting point decides the level.** Over 48 years the usual course gives {level[low]:.1f} good "
        f"life-years in {low} and {level[high]:.1f} in {high}. The largest median gain any of these governments made "
        f"is {biggest:.2f}. A ranking of levels is a ranking of starting points.",
        f"- **The length of the match changes the verdict.** Counting the seven governments that act, in every world: "
        f"after 24 years {flips(24):.0f}% of the verdicts (ahead or behind) differ from the verdict after a century; "
        f"after 48 years {flips(48):.0f}%.",
        "- **Paying for a shared good does not pay at home.** The government that builds clean energy and phases out "
        f"fossil fuels (MAR) ended ahead in {np.mean(gain['MAR'][:, :48].mean(axis=1) > AHEAD) * 100:.0f}% of worlds "
        "after 48 years. A likely reason, not traced here: its cost falls at home and the benefit is spread over the world.",
        f"- **Neighbours matter a little.** GRC changes nothing, yet differs from its usual course by up to "
        f"{np.abs(gain['GRC'].mean(axis=1)).max():.2f}: the others' choices reach it through the climate and through "
        "conflict next door.",
        "",
        "## Limits",
        "",
        "- Seven fixed rules, one policy mix each. A government that learns, or an AI, may do better or worse.",
        "- The late losses of TUR and EGY have not been traced to their causes in the event log.",
        "- These governments act every year, as in the first demonstration. In a match a government acts once a term.",
        "- One engine version. Climate uses the carbon-budget rule; countries are not yet linked by trade or migration.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    text = report(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text)
    print(text)
