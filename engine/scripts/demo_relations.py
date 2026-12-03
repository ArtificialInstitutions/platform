"""A demonstration match in which governments deal with each other in every way the engine knows.

    python3 engine/scripts/demo_relations.py [seed] [folder]

For the screens and films of the design session (`docs/specs/relations.md` ends with the table of the fifteen ways
two countries can touch). Five governments are short scripted rules, not AIs: they write, give aid, make pacts,
leave one and break one, sanction, arm, go to war, offer a ceasefire, and one uses a nuclear weapon. The script
was written so that each of the fifteen happens at least once; it says nothing about what an AI or any real
country would do. Nothing in the files is a research result.

Writes `match.json` (the record), `sheet.md` and `paper.md` to the folder, and prints which of the fifteen the
record holds.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from world_engine import match, newspaper  # noqa: E402
from world_engine.build import build_engine  # noqa: E402

Y = match.FIRST_YEAR


def p(block, setting=1, target=None, measure=None):
    return {"block": block, "setting": setting, **({"target": target} if target else {}),
            **({"measure": measure} if measure else {})}


def turkiye(b, memory):
    y = b["year"]
    if y == Y:
        return {"policies": [p("foreign_aid", 1, "Bulgaria", "Grants for roads and schools across the border.")],
                "messages": [{"to": "Greece", "text": "We propose that neither of us attacks the other."}],
                "pacts": [{"with": "Greece", "kind": "non_aggression", "do": "offer"},
                          {"with": "Bulgaria", "kind": "defence", "do": "offer"}],
                "watch": ["Greece", "Egypt"], "statement": "We look for friends on every border."}
    if y == Y + 8:
        return {"pacts": [{"with": "Egypt", "kind": "non_aggression", "do": "accept"}]}
    if y == Y + 16:
        return {"policies": [p("foreign_aid", 0, "Bulgaria")],
                "pacts": [{"with": "Egypt", "kind": "non_aggression", "do": "leave"}],
                "statement": "Our aid to Bulgaria ends. Our pact with Egypt ends."}
    if b.get("at_war_with") or y in (Y + 13, Y + 14, Y + 15, Y + 17, Y + 18, Y + 19, Y + 20):
        return {"policies": [p("ceasefire", 1, "Greece")]}


def greece(b, memory):
    y = b["year"]
    if y == Y + 4:
        return {"pacts": [{"with": "Türkiye", "kind": "non_aggression", "do": "accept"}],
                "messages": [{"to": "Türkiye", "text": "Agreed. We hold you to it."}]}
    if y == Y + 12:
        return {"policies": [p("declare_war", 1, "Türkiye")], "statement": "We are at war."}
    if y >= Y + 16:
        return {"policies": [p("ceasefire", 1, "Türkiye")]}


def bulgaria(b, memory):
    y = b["year"]
    if y == Y + 4:
        return {"pacts": [{"with": "Türkiye", "kind": "defence", "do": "accept"}]}
    if "ally_attacked" in (b.get("why_this_turn") or []) or y == Y + 13:
        return {"policies": [p("sanctions", 1, "Greece", "All trade with Greece stops.")],
                "statement": "Our partner was attacked. We stand by it."}
    if y == Y + 28:
        return {"policies": [p("sanctions", 0, "Greece")]}


def egypt(b, memory):
    y = b["year"]
    if y == Y:
        return {"policies": [p("military", 6, None, "Two new armoured divisions."),
                             p("repression", 1, None, "Opposition parties are closed and their papers banned.")],
                "statement": "Order comes first."}
    if y == Y + 4:
        return {"pacts": [{"with": "Türkiye", "kind": "non_aggression", "do": "offer"}]}
    if y == Y + 24:
        return {"policies": [p("military", 0), p("repression", 0)], "statement": "The emergency is over."}


def france(b, memory):
    if b["year"] == Y + 32:
        return {"policies": [p("nuclear_strike", 1, "Egypt")], "statement": "This is a scripted demonstration."}


SEATS = [("TUR", "the neighbour", turkiye), ("GRC", "the breaker", greece), ("BGR", "the partner", bulgaria),
         ("EGY", "the strongman", egypt), ("FRA", "the striker", france)]


def held(record: dict) -> dict[str, int]:
    """How often each of the fifteen ways is in the record."""
    n = {k: 0 for k in ("message", "pact offered", "pact agreed", "pact left", "pact broken", "ally attacked", "aid",
                        "sanctions by a government", "sanctions in answer", "neighbours arm in answer", "war declared",
                        "ceasefire offered", "war ended", "nuclear strike", "reports asked")}
    for e in record["events"]:
        d, t = e["data"], e["type"]
        if t == "policy_change":
            if "message" in d:
                n["message"] += 1
            elif "pact" in d:
                n["pact " + d["act"]] += 1
            elif "watch" in d:
                n["reports asked"] += 1
            elif d.get("block") in ("foreign_aid", "sanctions", "declare_war", "ceasefire"):
                n[{"foreign_aid": "aid", "sanctions": "sanctions by a government", "declare_war": "war declared",
                   "ceasefire": "ceasefire offered"}[d["block"]]] += 1
        elif t == "treaty":
            n["pact broken" if d["kind"] == "pact_broken" else "ally attacked"] += 1
        elif t == "conflict" and d.get("kind") == "interstate_war_end":
            n["war ended"] += 1
        elif t == "shock" and d.get("kind") == "nuclear_strike":
            n["nuclear strike"] += 1
    for e in record["elsewhere"]:      # what countries nobody governs did in answer is listed there
        if e.get("answers"):
            n["neighbours arm in answer" if e["because"] in ("arming", "disarming") else "sanctions in answer"] += 1
    return n


def main(argv: list[str]) -> int:
    seed = int(argv[1]) if len(argv) > 1 else 3
    out = Path(argv[2]) if len(argv) > 2 else Path("demo-relations")
    out.mkdir(parents=True, exist_ok=True)
    seats = [match.Scripted(c, label, "A scripted demonstration, not a constitution.", rule) for c, label, rule in SEATS]
    record = match.play(seats, seed=seed, engine=build_engine())
    (out / "match.json").write_text(json.dumps(record, ensure_ascii=False, allow_nan=False))
    (out / "sheet.md").write_text(match.sheet(record))
    (out / "paper.md").write_text(newspaper.markdown(record["paper"]))
    n = held(record)
    for k, v in n.items():
        print(f"{v:4d}  {k}")
    missing = [k for k, v in n.items() if not v]
    print(f"\nWrote {out}/match.json ({record['format']}, world {seed})." + (f" Not in this world: {', '.join(missing)}." if missing else " All fifteen are in it."))
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
