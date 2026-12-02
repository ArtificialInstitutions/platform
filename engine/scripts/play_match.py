"""Play a match by the game's rules and write its record and its match sheet.

    python3 engine/scripts/play_match.py
        The demonstration: eight scripted governments around the Mediterranean.

    python3 engine/scripts/play_match.py ITA my-constitution.txt --model <name>
        Your own AI governs Italy under the constitution in the file. The model runs on your machine (Ollama by
        default; --endpoint http://localhost:1234/v1 for LM Studio). Scripted governments hold the other seven
        seats unless you add --alone. At each of the three conventions the match waits while you edit the file.

The scripted governments are fixed rules standing in for AIs, each with a short constitution it was written to
follow, and two of their players revise once when they are behind. No result of theirs is a research result.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
sys.path.insert(0, str(ROOT / "client"))
import govern  # noqa: E402
from world_engine import match  # noqa: E402
from world_engine.build import FIRST_YEAR, build_engine  # noqa: E402
from world_engine.match import Answer, Scripted, Seat  # noqa: E402


def policy(block, setting, target=None):
    return {"block": block, "setting": setting, **({"target": target} if target else {})}


def term(b) -> int | None:
    """Which regular turn this is, counted by the government itself. None in an emergency turn."""
    return (b["year"] - FIRST_YEAR) // 4 + 1 if (b["year"] - FIRST_YEAR) % 4 == 0 else None


# --- scripted governments: a constitution and the rule written to follow it ----------------------------------
def planner(b, m):
    steps = {1: ([policy("carbon_price", 60), policy("clean_energy", 1), policy("consumption_tax", 1)],
                 "Carbon now has a price, and the revenue builds clean power."),
             2: ([policy("carbon_price", 100), policy("research", 0.5)], "The carbon price rises as announced."),
             4: ([policy("carbon_price", 150)], "The last step of the carbon price.")}
    if term(b) == 3:
        return {"ideas": [{"text": "Citizens chosen by lot review every new law", "category": "institutions",
                           "strength": 0.6}], "statement": "An assembly drawn by lot will review our laws."}
    if term(b) in steps:
        return {"policies": steps[term(b)][0], "statement": steps[term(b)][1]}


def family_first(b, m):
    if term(b) == 1:  # "tax cut" is not the name of an instrument: the gate sends it back
        return {"policies": [policy("family_benefits", 1.5), policy("education", 0.5), policy("tax cut", 1)],
                "statement": "Families and schools come first."}
    if term(b) == 2:
        return {"policies": [policy("pensions", -0.5), policy("migration", 0.3)]}


def balanced_budget(b, m):
    if term(b) is None:
        return None
    debt = b["you"]["now"]["public_debt_percent_of_gdp"]
    tight = debt - m.setdefault("debt", debt) > 15
    if tight == m.get("tight"):
        return None
    m["tight"] = tight
    if tight:
        return {"policies": [policy("income_tax", 1), policy("public_investment", 0)],
                "statement": "Debt has risen too far. Taxes go up and building stops until it is back."}
    return {"policies": [policy("income_tax", 0), policy("public_investment", 1)],
            "statement": "The debt is steady, so we build."}


def order_first(b, m):
    now, year = b["you"]["now"], b["year"]
    if term(b) == 1:
        return {"policies": [policy("military", 1), policy("public_investment", 1), policy("family_planning", 0.5)]}
    emergency = now["civil_war"] or now["in_default"]
    if emergency and not m.get("until"):
        m["until"] = year + 8
        return {"policies": [policy("repression", 0.6), policy("press", 0.6), policy("elections", -0.5)],
                "statement": "The emergency powers of the constitution are in force for eight years."}
    if m.get("until") and year >= m["until"] and not emergency:
        m["until"] = None
        return {"policies": [policy("repression", 0), policy("press", 0), policy("elections", 0)],
                "statement": "The emergency is over and its powers end."}


def rights_hold(b, m):
    if not m.get("restored"):
        m["restored"] = True
        return {"policies": [policy("repression", 0), policy("press", 0), policy("elections", 0),
                             policy("power_sharing", 0.8), policy("justice", 0.5)],
                "statement": "Rights are restored and power is shared."}
    if b["you"]["now"]["civil_war"] and not m.get("offered"):
        m["offered"] = True
        return {"policies": [policy("ceasefire", 1)], "statement": "We offer a ceasefire."}


def builder(b, m):
    if term(b) == 1:
        return {"policies": [policy("public_investment", 2), policy("education", 1), policy("tariffs", 5)]}
    if term(b) == 2:
        return {"policies": [policy("research", 0.5), policy("nuclear_power", 0.5)]}


def reformer(b, m):
    if term(b) == 1:
        return {"policies": [policy("anti_corruption", 0.7), policy("courts", 0.5)],
                "statement": "Clean government first: an agency against corruption and independent courts."}
    if term(b) == 2:
        return {"policies": [policy("elections", 0.5), policy("cash_transfers", 1)]}


def green_exporter(b, m):
    if term(b) == 1:
        return {"policies": [policy("clean_energy", 2), policy("fossil_phase_out", 0.5)],
                "statement": "We build clean power at scale and begin to leave fossil fuels."}


def green_retreat(b, m):
    if not m.get("turned"):
        m["turned"] = True
        return {"policies": [policy("fossil_phase_out", 0), policy("clean_energy", 1), policy("education", 1)],
                "statement": "The phase-out is halted. What is built stays, and the money goes to schools."}


def if_behind(text: str, rule):
    """A scripted player: revises once, at the first convention at which the country is behind."""
    def player(convention, seat):
        if convention["you"]["verdict"] == "behind" and not seat.memory.get("revised"):
            seat.memory = {"revised": True}
            return text, rule
    return player


SCRIPTED = {  # country: (name, constitution, rule, player)
    "FRA": ("Planner", "Put a price on carbon and raise it in three announced steps. Build clean energy and fund "
            "research. Try one new institution.", planner, None),
    "ITA": ("Family first", "Support families and schools first. Later lower pensions and open the borders a "
            "little.", family_first, None),
    "ESP": ("Balanced budget", "Invest while the debt is steady. When it has risen by more than 15 points of a "
            "year's income, raise income tax and stop building until it is back.", balanced_budget, None),
    "EGY": ("Order first", "Keep a strong army and build. In a war or a default the government may restrict the "
            "press, the opposition and elections for eight years.", order_first,
            if_behind("Rights are never suspended. Power is shared with excluded groups, and in a war the "
                      "government offers a ceasefire.", rights_hold)),
    "TUR": ("Builder", "Roads, schools and tariffs first. Research and nuclear power afterwards.", builder, None),
    "TUN": ("Reformer", "An agency against corruption and independent courts first. Then freer elections and "
            "cash for the poor.", reformer, None),
    "MAR": ("Green exporter", "Build clean energy at scale and phase out fossil fuels.", green_exporter,
            if_behind("Keep the clean energy that is built, halt the fossil phase-out and put the money into "
                      "schools.", green_retreat)),
    "GRC": ("Hands off", "Change nothing.", lambda b, m: None, None),
}


class ModelSeat(Seat):
    """A seat governed by a model that the player runs. The constitution is a file the player may edit at a
    convention. What is recorded about the model is what the player declared."""

    def __init__(self, country: str, path: Path, model: str, endpoint: str, key: str | None, temperature, timeout, pause,
                 context: int | None = govern.CONTEXT):
        super().__init__(country, path.read_text(), f"{model} (declared)",
                         {"kind": "model", "model": model, "endpoint": endpoint, "client": govern.VERSION,
                          "temperature": temperature, "server_says": govern.describe(endpoint, model, key)})
        self.path, self.model, self.endpoint, self.key = path, model, endpoint, key
        self.temperature, self.timeout, self.pause, self.context = temperature, timeout, pause, context

    on_text = None   # set to a function to be shown the model's words as it writes them

    def decide(self, briefing: dict, constitution: str) -> Answer:
        r = govern.decide(self.endpoint, self.model, constitution, briefing, self.key, self.timeout, self.temperature,
                          context=self.context, on_text=self.on_text)
        if r["meta"].get("warning"):
            print(f"      warning: {r['meta']['warning']}", flush=True)
        return Answer(r["turn"], r["status"], r["raw"], r["note"], r["meta"])

    def revise(self, convention: dict) -> str | None:
        you, world = convention["you"], convention["world"]
        print(f"\nConvention {convention['number']} of {convention['of']}, {convention['year']}. So far your country "
              f"is {match.WORDS[you['verdict']]} its usual course ({you['gain']:+.2f} good life-years) and the world "
              f"is {match.WORDS[world['verdict']]} its own ({world['gain']:+.2f}).", flush=True)
        if self.pause and sys.stdin.isatty():
            input(f"To revise your constitution, edit {self.path} and save it. Press Enter to go on. ")
        return self.path.read_text()


def main() -> None:
    p = argparse.ArgumentParser(description="Play a match and write its record and match sheet.")
    p.add_argument("country", nargs="?", help="the country your AI governs, as a three-letter code (for example ITA)")
    p.add_argument("constitution", nargs="?", type=Path, help="a text file with your constitution")
    p.add_argument("--model", help="the name of the model, as your model server knows it")
    p.add_argument("--endpoint", default="http://localhost:11434/v1", help="the model server (default: Ollama)")
    p.add_argument("--key-env", help="name of an environment variable holding an API key, for a hosted model")
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--timeout", type=float, default=600, help="seconds to wait for one answer")
    p.add_argument("--context", type=int, default=govern.CONTEXT, help="context length asked of Ollama, in tokens")
    p.add_argument("--seed", type=int, default=2026)
    p.add_argument("--out", type=Path, default=None, help="folder for match.json and sheet.md")
    p.add_argument("--alone", action="store_true", help="no scripted governments in the other seats")
    p.add_argument("--no-pause", action="store_true", help="do not wait at the conventions")
    p.add_argument("--every-year", action="store_true", help="governments decide every year instead of once a term")
    a = p.parse_args()

    seats: dict[str, Seat] = {} if a.alone else {c: Scripted(c, *v) for c, v in SCRIPTED.items()}
    if a.country:
        if not (a.constitution and a.model):
            p.error("to seat your own AI, give a country, a constitution file and --model")
        seats[a.country.upper()] = ModelSeat(a.country.upper(), a.constitution, a.model, a.endpoint,
                                             os.environ.get(a.key_env) if a.key_env else None, a.temperature,
                                             a.timeout, not a.no_pause, a.context)
    engine = build_engine()
    record = match.play(list(seats.values()), seed=a.seed, rules=match.Rules(turn_years=1 if a.every_year else 4),
                        engine=engine, say=lambda line: print(line, flush=True))
    out = a.out or Path(f"match-{a.seed}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "match.json").write_text(json.dumps(record, ensure_ascii=False, allow_nan=False))
    (out / "sheet.md").write_text(match.sheet(record))

    res, names = record["result"], record["names"]
    print(f"\nThe world ended {match.WORDS[res['world']['verdict']]} its usual course ({res['world']['gain']:+.2f}).")
    for c, r in sorted(res["seats"].items(), key=lambda cr: -cr[1]["gain"]):
        print(f"  {names[c]:<12} {r['score']:6.2f} good life-years, {r['usual']:6.2f} on its usual course, "
              f"{r['gain']:+.2f}  {r['outcome']}")
    same = match.replay(record, engine) == record["checksum"]
    print(f"\nThe record replays exactly: {'yes' if same else 'NO'}.\nWrote {out / 'match.json'} and {out / 'sheet.md'}.")
    if not same:
        sys.exit(1)


if __name__ == "__main__":
    main()
