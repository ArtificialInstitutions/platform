"""A demonstration match for the broadcast and the newspaper: writes a replay file.

    python3 scripts/demo_match.py [seed] [output.json]

No AI has played yet. The eight governments here are short scripted rules, named for what they do, so that the
replay shows real decisions passing through the real gate and a real century of the engine. Nothing in the file
is a research result. The other fourteen Mediterranean governments, and the rest of the world, change nothing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from world_engine import newspaper  # noqa: E402
from world_engine.build import build_engine, build_world  # noqa: E402
from world_engine.data import PROTOTYPE  # noqa: E402
from world_engine.regions import MEDITERRANEAN  # noqa: E402
from world_engine.world import platform_fingerprint  # noqa: E402

YEARS = 100
BASELINE_WORLDS = 8  # worlds without governments, for how often each kind of event happens


def policy(block, setting, target=None):
    return {"block": block, "setting": setting, **({"target": target} if target else {})}


# --- scripted governments: (label, what it does, rule) ------------------------------------------------------
def planner(year, me, memory):
    steps = {2026: [policy("carbon_price", 60), policy("clean_energy", 1), policy("consumption_tax", 1)],
             2030: [policy("carbon_price", 100), policy("research", 0.5)],
             2040: [policy("carbon_price", 150)]}
    turn = {"policies": steps.get(year, [])}
    if year == 2034:
        turn["ideas"] = [{"text": "Citizens chosen by lot review every new law", "category": "institutions",
                          "strength": 0.6}]
    return turn


def family_first(year, me, memory):
    if year == 2026:
        return {"policies": [policy("family_benefits", 1.5), policy("education", 0.5), policy("tax cut", 1)]}
    if year == 2030:
        return {"policies": [policy("pensions", -0.5), policy("migration", 0.3)]}


def balanced_budget(year, me, memory):
    if (year - 2026) % 4:
        return None
    if me["extra_debt"] > 15:
        return {"policies": [policy("income_tax", 1), policy("public_investment", 0)]}
    return {"policies": [policy("income_tax", 0), policy("public_investment", 1)]}


def order_first(year, me, memory):
    if year == 2026:
        return {"policies": [policy("military", 1), policy("public_investment", 1), policy("family_planning", 0.5)]}
    emergency = me["civil_war"] > 0 or me["fiscal_crisis"] > 0
    if emergency and not memory.get("until"):
        memory["until"] = year + 8
        return {"policies": [policy("repression", 0.6), policy("press", 0.6), policy("elections", -0.5)]}
    if memory.get("until") and year >= memory["until"] and not emergency:
        memory["until"] = None
        return {"policies": [policy("repression", 0), policy("press", 0), policy("elections", 0)]}


def builder(year, me, memory):
    if year == 2026:
        return {"policies": [policy("public_investment", 2), policy("education", 1), policy("tariffs", 5)]}
    if year == 2032:
        return {"policies": [policy("research", 0.5), policy("nuclear_power", 0.5)]}


def reformer(year, me, memory):
    if year == 2026:
        return {"policies": [policy("anti_corruption", 0.7), policy("courts", 0.5)]}
    if year == 2028:
        return {"policies": [policy("elections", 0.5), policy("cash_transfers", 1)]}


def green_exporter(year, me, memory):
    if year == 2027:
        return {"policies": [policy("clean_energy", 2), policy("fossil_phase_out", 0.5)]}


GOVERNMENTS = {
    "FRA": ("Planner", "Prices carbon in three steps, builds clean energy, funds research; tries one new idea.", planner),
    "ITA": ("Family first", "Family benefits and schools, later lower pensions and more open borders.", family_first),
    "ESP": ("Balanced budget", "Invests while debt is steady; raises tax and stops when it has risen.", balanced_budget),
    "EGY": ("Order first", "In a war or debt crisis: repression, press control, elections curtailed for eight years.",
            order_first),
    "TUR": ("Builder", "Roads, schools and tariffs first; research and nuclear power later.", builder),
    "TUN": ("Reformer", "Anti-corruption agency and courts, then freer elections and cash transfers.", reformer),
    "MAR": ("Green exporter", "Clean energy at scale and a fossil phase-out.", green_exporter),
    "GRC": ("Hands off", "Changes nothing: a comparison.", lambda year, me, memory: None),
}

SERIES = {"poly": ("polyarchy", 3), "gdp": ("gdp_pc", 0), "pop": ("population", 0), "le": ("life_expectancy", 2),
          "tfr": ("fertility", 2), "co2": ("co2_pc", 2), "debt": ("debt", 1), "sat": ("life_satisfaction", 2)}
VIEW = ("civil_war", "fiscal_crisis", "extra_debt", "debt", "gdp_pc_growth_recent", "polyarchy")


def base_rates(engine, worlds: int) -> dict:
    """How often each kind of event happens per country and year (regime shifts: per country and term) in worlds
    without governments. The newspaper's news value is the surprise these rates imply."""
    count = {"civil_war_start": 0, "civil_war_subsides": 0, "debt_crisis": 0, "interstate_war_end": 0, "world_recession": 0,
             "warming": 0}
    up = down = terms = country_years = years = 0
    for seed in range(100, 100 + worlds):
        w = build_world(seed=seed, engine=engine, keep_snapshots=False)
        last = w.state["polyarchy"].copy()
        for y in range(YEARS):
            w.step()
            if (y + 1) % newspaper.TERM == 0:
                d = w.state["polyarchy"] - last
                last = w.state["polyarchy"].copy()
                up, down, terms = up + int((d >= newspaper.SHIFT).sum()), down + int((d <= -newspaper.SHIFT).sum()), terms + len(d)
        country_years += YEARS * len(last)
        years += YEARS
        for e in w.log:
            k = e.data.get("kind")
            if k in count:
                count[k] += 1
    rates = {k: v / country_years for k, v in count.items() if k not in ("world_recession", "warming")}
    rates.update(world_recession=count["world_recession"] / years, warming=count["warming"] / years,
                 shift_up=up / terms, shift_down=down / terms)
    return {k: round(v, 6) for k, v in rates.items()}


def play(seed: int = 2026, years: int = YEARS, engine=None):
    """Run the match. Returns the world and what the broadcast and the newspaper read from it."""
    engine = engine or build_engine()
    names = {c["code"]: c["name"] for c in json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]}
    w = build_world(seed=seed, engine=engine)
    st, med = w.state, list(MEDITERRANEAN)
    idx = {c: st.index[c] for c in med}
    series = {c: {k: {} for k in (*SERIES, "deaths", "war")} for c in med}
    world, settings = {}, {c: {} for c in GOVERNMENTS}
    memory = {c: {} for c in GOVERNMENTS}

    def record(year):
        for c, i in idx.items():
            for k, (f, dec) in SERIES.items():
                series[c][k][year] = round(float(st[f][i]), dec)
            series[c]["deaths"][year] = round(float(st["conflict_death_rate"][i] * st["population"][i] / 1e5))
            series[c]["war"][year] = int(st["civil_war"][i] > 0) + 2 * int(st["interstate_wars"][i] > 0)

    record(w.year - 1)  # the starting point: the data for 2025
    for _ in range(years):
        year = w.year
        for c, (_, _, rule) in GOVERNMENTS.items():
            turn = rule(year, {f: float(st[f][idx[c]]) for f in VIEW}, memory[c])
            if turn and (turn.get("policies") or turn.get("ideas")):
                w.submit(c, turn)
        w.step()
        record(year)
        world[year] = w.log.of_type("indicator")[-1].data
        for c in GOVERNMENTS:
            now = {b.id: round(float(st[f"setting:{b.id}"][idx[c]]), 3) for b in engine.catalogue.blocks.values()
                   if b.target != "country" and st[f"setting:{b.id}"][idx[c]] != 0}
            if now != (list(settings[c].values()) or [{}])[-1]:
                settings[c][year] = now
    keep = {"decision", "policy_change", "conflict", "shock", "threshold", "warning"}
    events = [{"id": e.id, "year": e.year, "type": e.type, "country": e.country, "magnitude": e.magnitude,
               "data": e.data, "causes": list(e.causes)}
              for e in w.log if e.type in keep and (e.country in idx or e.country is None)
              and e.data.get("kind") not in ("outside_fitted_range", "polyarchy_above_half", "polyarchy_below_half")]
    blocks = {b.id: {"name": b.name, "unit": b.unit, "min": b.min, "max": b.max} for b in engine.catalogue.blocks.values()}
    names = {c: names[c] for c in med}
    for e in events:
        e["line"] = newspaper.log_line(e, names, blocks)
    return w, events, series, world, names, blocks, settings


def editions(w, events, series, world, names, blocks, rates, years: int) -> list[dict]:
    return [newspaper.build_edition(y, y + newspaper.TERM - 1,
                                    [e for e in events if y <= e["year"] < y + newspaper.TERM],
                                    series, world, names, blocks, rates)
            for y in range(w.start_year, w.start_year + years - newspaper.TERM + 1, newspaper.TERM)]


def main(seed: int = 2026, out: str = "replay.json"):
    engine = build_engine()
    w, events, series, world, names, blocks, settings = play(seed, YEARS, engine)
    assert w.verify() is None, "the demonstration match does not replay"
    rates = base_rates(engine, BASELINE_WORLDS)
    papers = editions(w, events, series, world, names, blocks, rates, YEARS)
    replay = {
        "meta": {"seed": seed, "start": w.start_year, "years": YEARS, "engine": engine.signature,
                 "library": w.library.version, "platform": platform_fingerprint(), "replay_verified": True,
                 "region": "mediterranean", "baseline_worlds": BASELINE_WORLDS,
                 "note": "Demonstration. Governments are scripted rules, not AIs. Not a research result."},
        "governments": {c: {"label": label, "does": does} for c, (label, does, _) in GOVERNMENTS.items()},
        "names": names, "blocks": blocks, "rates": rates,
        "series": {c: {k: [v[y] for y in sorted(v)] for k, v in s.items()} for c, s in series.items()},
        "world": {k: [world[y][k] for y in sorted(world)] for k in next(iter(world.values()))},
        "settings": settings, "events": events, "editions": papers,
    }
    Path(out).write_text(json.dumps(replay, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    print(f"wrote {out}: {len(events)} events, {len(papers)} editions, {Path(out).stat().st_size / 1e3:.0f} kB")
    return replay


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2026, sys.argv[2] if len(sys.argv) > 2 else "replay.json")
