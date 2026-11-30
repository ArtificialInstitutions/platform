"""A playable match for the globe prototype: one player, three key moments, every path played in advance.

    python3 scripts/globe_match.py [output folder]

The player holds Egypt. When a war starts, the country defaults or the world enters a recession, the match
stops and the player may amend the constitution: one of two clauses, or nothing. Three such moments, three
choices each, so at most 27 centuries; all are run here with the real engine and the same luck, and the page
only shows the one the player walks. The player never sees another path (decision 36).

No AI has played. The government is a short rule that turns the constitution's articles into policies every
year, and the amendments are written in advance. In the game the player would write the text and their own AI
would read it. Nothing here is a research result.

The score is good life-years (decision 35): life expectancy times life satisfaction on a scale from 0 to 1,
averaged over the century. The measure is Veenhoven's happy life-expectancy (1996).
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

PLAYER, SEED, YEARS = "EGY", 2026, 100
MOMENTS, GAP, LAST = 3, 5, 2110   # at most three key moments, five years apart, none in the last fifteen years

FOUNDING = {"id": "founding", "title": "The state builds", "slot": "founding",
            "text": "The state invests in roads, ports and schools."}
CLAUSES = {
    "emergency_order": ("emergency", "Order first", "In a war or a debt crisis the government may restrict the press, "
                        "the opposition and elections for up to eight years."),
    "emergency_rights": ("emergency", "Rights hold", "Rights are never suspended. In a war the government shares power "
                         "with excluded groups and seeks a ceasefire."),
    "people_net": ("people", "A floor for everyone", "The state guarantees cash support and health care to those who "
                   "need them."),
    "people_taxcut": ("people", "Lighter taxes", "Taxes on income and on spending are cut."),
    "security_army": ("security", "A strong army", "The armed forces are enlarged."),
    "security_schools": ("security", "Schools before soldiers", "Military spending is cut and the money goes to schools."),
    "budget_austerity": ("budget", "Live within our means", "Income tax rises and public building stops until the debt "
                         "is under control."),
    "budget_invest": ("budget", "Invest out of it", "The state builds and funds research on a large scale."),
}
OFFERS = {  # for each kind of moment, the pairs of clauses offered, in order; the first pair whose subject is still open
    "war": [("emergency_order", "emergency_rights"), ("security_army", "security_schools")],
    "recession": [("people_net", "people_taxcut"), ("budget_austerity", "budget_invest")],
    "default": [("budget_austerity", "budget_invest"), ("people_net", "people_taxcut")],
}
SERIES = {"le": ("life_expectancy", 2), "sat": ("life_satisfaction", 2), "gdp": ("gdp_pc", 0), "debt": ("debt", 1),
          "poly": ("polyarchy", 3)}
LAYERS = {"gdp": ("gdp_pc", 0), "poly": ("polyarchy", 2)}


def programme(articles: list[str], me: dict, year: int, memory: dict) -> dict[str, float]:
    """The stand-in for an AI: what the government does under the constitution as it stands. Later articles
    prevail over earlier ones."""
    p = {"public_investment": 1.0, "education": 0.5}
    for a in articles:
        if a == "emergency_order":
            if me["civil_war"] > 0 or me["fiscal_crisis"] > 0:
                memory["until"] = year + 8
            on = year <= memory.get("until", -1)
            p.update(repression=0.6 if on else 0.0, press=0.6 if on else 0.0, elections=-0.5 if on else 0.0)
        elif a == "emergency_rights":
            p.update(power_sharing=0.8, justice=0.5, ceasefire=1.0 if me["civil_war"] > 0 else 0.0)
        elif a == "people_net":
            p.update(cash_transfers=1.5, health=1.0)
        elif a == "people_taxcut":
            p.update(income_tax=-1.5, consumption_tax=-1.0)
        elif a == "security_army":
            p.update(military=2.0)
        elif a == "security_schools":
            p.update(military=-1.0, education=2.0)
        elif a == "budget_austerity":
            p.update(income_tax=1.5, public_investment=0.0)
        elif a == "budget_invest":
            p.update(public_investment=2.5, research=1.0)
    return p


def offer(kind: str, articles: list[str]) -> tuple[str, str]:
    taken = {CLAUSES[a][0] for a in articles}
    return next((pair for pair in OFFERS[kind] if CLAUSES[pair[0]][0] not in taken), OFFERS[kind][0])


def play(engine, names, blocks, choices: tuple[int, ...], layers: bool = False) -> dict:
    """Play with the given choices at the first key moments. Stops at the first moment without a choice."""
    w = build_world(seed=SEED, engine=engine, keep_snapshots=False)
    st, i = w.state, w.state.index[PLAYER]
    med = {c: st.index[c] for c in MEDITERRANEAN}
    articles: list[str] = []
    memory: dict = {}
    moments, feed, last = [], [], -99
    s = {k: [] for k in (*SERIES, "pop", "co2", "gly", "war", "deaths")}
    world = {"warming": [], "co2": [], "pop": []}
    good = {c: [] for c in med}          # good life-years of every Mediterranean country, each year
    lay = {k: [] for k in (*LAYERS, "co2", "pop", "war")} if layers else None

    def record():
        for k, (f, dec) in SERIES.items():
            s[k].append(round(float(st[f][i]), dec))
        s["pop"].append(round(float(st["population"][i]) / 1e6, 2))
        s["co2"].append(round(float(st["co2_pc"][i] * st["population"][i]) / 1e6))   # million tonnes a year
        s["gly"].append(round(float(st["life_expectancy"][i] * st["life_satisfaction"][i] / 10.0), 2))
        s["war"].append(int(st["civil_war"][i] > 0))
        s["deaths"].append(round(float(st["conflict_death_rate"][i] * st["population"][i] / 1e5)))
        if lay is not None:
            for k, (f, dec) in LAYERS.items():
                lay[k].append(np.round(st[f], dec).tolist())
            lay["co2"].append(np.round(st["co2_pc"] * st["population"] / 1e6, 0).tolist())   # million tonnes a year
            lay["pop"].append(np.round(st["population"] / 1e6, 2).tolist())
            lay["war"].append((st["civil_war"] > 0).astype(int).tolist())

    record()  # the data for 2025
    pending = None
    for _ in range(YEARS):
        year = w.year
        me = {f: float(st[f][i]) for f in ("civil_war", "fiscal_crisis")}
        w.submit(PLAYER, {"policies": [{"block": b, "setting": v} for b, v in programme(articles, me, year, memory).items()]})
        seen = len(w.log)
        w.step()
        record()
        ind = w.log.of_type("indicator")[-1].data
        world["warming"].append(ind["warming_c"]); world["co2"].append(ind["co2_gt"]); world["pop"].append(ind["population_bn"])
        for c, k in med.items():
            good[c].append(float(st["life_expectancy"][k] * st["life_satisfaction"][k] / 10.0))
        kind = trigger = None
        for e in list(w.log)[seen:]:
            ev = {"id": e.id, "year": e.year, "type": e.type, "country": e.country, "magnitude": e.magnitude, "data": e.data}
            k = e.data.get("kind")
            mine, whole = e.country == PLAYER, e.country is None
            if not (mine or whole) or e.type in ("decision", "indicator", "effect") or k in ("polyarchy_above_half", "polyarchy_below_half", "outside_fitted_range"):
                continue
            line = newspaper.log_line(ev, names, blocks)
            if line:
                feed.append({"year": e.year, "tone": "act" if e.type == "policy_change" else "war" if k == "civil_war_start"
                             else "calm" if k == "civil_war_subsides" else "world" if whole else "shock", "line": line})
            found = "war" if mine and k == "civil_war_start" else "default" if mine and k == "debt_crisis" \
                else "recession" if whole and k == "world_recession" else None
            if found and (kind is None or found in ("war", "default")):
                kind, trigger = found, line
        if kind and len(moments) < MOMENTS and year <= LAST and year - last >= GAP:
            a, b = offer(kind, articles)
            moment = {"year": year, "kind": kind, "what": trigger,
                      "options": [{"id": x, "title": CLAUSES[x][1], "text": CLAUSES[x][2]} for x in (a, b)]}
            if len(moments) >= len(choices):
                pending = moment
                break
            pick = choices[len(moments)]
            moment["chosen"] = pick
            if pick < 2:
                articles.append((a, b)[pick])
            moments.append(moment)
            last = year
    out = {"to": w.year - 1, "series": s, "world": world, "feed": feed, "moments": moments,
           "articles": [FOUNDING["id"], *articles]}
    if pending:
        out["moment"] = pending
    else:
        table = sorted(((c, round(float(np.mean(v)), 2)) for c, v in good.items()), key=lambda cv: -cv[1])
        out["final"] = {"score": round(float(np.mean(good[PLAYER])), 2), "table": table}
    if lay is not None:
        out["layers"] = lay
    return out


def main(folder: str = "."):
    engine = build_engine()
    countries = json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]
    names = {c["code"]: c["name"] for c in countries}
    blocks = {b.id: {"name": b.name, "unit": b.unit, "min": b.min, "max": b.max} for b in engine.catalogue.blocks.values()}
    nodes, todo = {}, [()]
    while todo:
        path = todo.pop()
        nodes["".join(map(str, path))] = node = play(engine, names, blocks, path)
        if "moment" in node:
            todo += [path + (c,) for c in (0, 1, 2)]
        print(f"  path {''.join(map(str, path)) or '-'}: to {node['to']}" + (f", score {node['final']['score']}" if "final" in node else f", {node['moment']['kind']}"), flush=True)
    quiet = max((k for k in nodes if set(k) <= {"2"}), key=len)       # the path on which nothing was ever amended
    base = play(engine, names, blocks, tuple(int(c) for c in quiet), layers=True)
    codes = build_world(seed=SEED, engine=engine, keep_snapshots=False).state.countries
    finals = [n["final"]["score"] for n in nodes.values() if "final" in n]
    match = {
        "meta": {"player": PLAYER, "name": names[PLAYER], "seed": SEED, "start": 2026, "years": YEARS,
                 "engine": engine.signature, "paths": len(finals), "lowest": min(finals), "highest": max(finals),
                 "note": "Prototype. The government is a scripted rule and the amendments are written in advance. "
                         "Not a research result."},
        "founding": FOUNDING, "clauses": {k: {"slot": v[0], "title": v[1], "text": v[2]} for k, v in CLAUSES.items()},
        "names": {c: names[c] for c in MEDITERRANEAN}, "nodes": nodes,
    }
    layers = {"codes": list(codes), "nums": {c["code"]: str(c["num"]).zfill(3) for c in countries},
              "names": names, **base["layers"]}
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    (out / "match.json").write_text(json.dumps(match, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    (out / "layers.json").write_text(json.dumps(layers, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
    print(f"wrote {out}/match.json ({(out / 'match.json').stat().st_size / 1e3:.0f} kB, {len(nodes)} nodes, {len(finals)} endings, "
          f"scores {min(finals)} to {max(finals)}) and layers.json ({(out / 'layers.json').stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
