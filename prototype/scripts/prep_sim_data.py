"""Turn data/countries.json into the compact starting state the simulation reads.

Missing values are estimated from the five most similar countries on the same
continent (by income, or by HDI when income itself is missing) and listed in
each country's `est` field so the site can label them.
"""
import csv, json, math, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
C = json.load(open(ROOT / "data/countries.json"))

FIELDS = {  # sim field: (indicator, transform)
    "gdp": ("gdp_pc_ppp", None),
    "le": ("life_expectancy", None),
    "sch": ("schooling_years", None),
    "pov": ("extreme_poverty_pct", lambda v: v / 100),
    "gini": ("gini", None),
    "hap": ("life_satisfaction", None),
    "hdi": ("hdi", None),
    "civ": ("civil_liberties", None),
    "par": ("participatory_democracy", None),
    "lib": ("liberal_democracy", None),
    "rol": ("rule_of_law", None),
    "cor": ("political_corruption", None),
    "co2": ("co2_per_capita", None),
    "lc": ("low_carbon_share_elec", lambda v: v / 100),
    "lce": ("low_carbon_share_energy", lambda v: v / 100),
    "mil": ("military_pct_gdp", lambda v: v / 100),
    "trade": ("trade_pct_gdp", lambda v: v / 100),
    "cdr": ("conflict_death_rate", None),
    "hom": ("homicide_rate", None),
}

# population growth from the OWID/UN series
popser, gdpser = {}, {}
for r in csv.DictReader(open(ROOT / "data/emissions_timeseries.csv")):
    if r["population"]:
        popser.setdefault(r["code"], {})[int(r["year"])] = float(r["population"])
        if r["gdp"]:
            gdpser.setdefault(r["code"], {})[int(r["year"])] = float(r["gdp"]) / float(r["population"])

recs = []
for c in C:
    ind = c["indicators"]
    if "population" not in ind:
        continue  # no sourced population: cannot simulate yet (Kosovo)
    r = {"code": c["code"], "name": c["name"], "cont": c["continent"], "num": c["iso_numeric"],
         "borders": c["borders"], "pop": ind["population"]["value"], "est": []}
    s = popser.get(c["code"], {})
    ys = sorted(y for y in s if y <= 2025)
    r["pg"] = (s[ys[-1]] / s[ys[-6]]) ** (1 / 5) - 1 if len(ys) >= 6 else 0.01
    # recent growth of income per person (Maddison Project via OWID), 10-year average to the latest year
    gs = gdpser.get(c["code"], {}); gy = sorted(gs)
    if len(gy) >= 11:
        r["gh"] = max(-0.05, min(0.08, (gs[gy[-1]] / gs[gy[-11]]) ** 0.1 - 1))
    for f, (k, tf) in FIELDS.items():
        if k in ind:
            v = ind[k]["value"]
            r[f] = tf(v) if tf else v
    recs.append(r)

def impute(field, key):
    for r in recs:
        if field in r:
            continue
        pool = [o for o in recs if field in o and o["cont"] == r["cont"] and key in o and key in r]
        if len(pool) < 3:
            pool = [o for o in recs if field in o and key in o and key in r]
        if key in r and pool:
            kv = math.log(r[key]) if key == "gdp" else r[key]
            pool.sort(key=lambda o: abs((math.log(o[key]) if key == "gdp" else o[key]) - kv))
            pool = pool[:5]
        else:
            pool = [o for o in recs if field in o and o["cont"] == r["cont"]]
        r[field] = statistics.median(o[field] for o in pool)
        r["est"].append(field)

impute("hdi", "le")
# Income where the World Bank has none: V-Dem's latent income series (Fariss et al. 2022),
# rescaled by the median ratio between the two sources across countries that have both.
vg = {}
for row in csv.DictReader(open(ROOT / "data/raw/github/vdem_1990plus.csv")):
    if row["e_gdppc"]:
        vg.setdefault(row["country_text_id"], {})[int(float(row["year"]))] = float(row["e_gdppc"]) * 1000
ratio = statistics.median(r["gdp"] / vg[r["code"]][max(vg[r["code"]])] for r in recs if "gdp" in r and r["code"] in vg)
for r in recs:
    if "gdp" not in r and r["code"] in vg:
        r["gdp"] = vg[r["code"]][max(vg[r["code"]])] * ratio
        r["est"].append("gdp")
impute("gdp", "hdi")
# low-carbon share of all energy: where missing, scale the electricity share by the
# median energy/electricity ratio of countries that report both
rat = statistics.median(r["lce"] / r["lc"] for r in recs if "lce" in r and r.get("lc", 0) > 0.05)
for r in recs:
    if "lce" not in r and "lc" in r:
        r["lce"] = r["lc"] * rat
        r["est"].append("lce")
FIELDS["gh"] = ("_", None)
for f in FIELDS:
    if f not in ("gdp", "hdi"):
        impute(f, "gdp")
print("energy/electricity low-carbon ratio", round(rat, 3))
for r in recs:
    if r["code"] not in {x["code"] for x in recs}:
        pass
    r["cdr"] = r.get("cdr", 0.0)
    for f in FIELDS:
        r[f] = round(r[f], 5)
    r["pop"] = round(r["pop"])
    r["pg"] = round(r["pg"], 5)

out = {"generated": "2026-11-27", "countries": recs}
(ROOT / "site").mkdir(exist_ok=True)
json.dump(out, open(ROOT / "site/countries.json", "w"), separators=(",", ":"))
srcs = json.load(open(ROOT / "data/sources.json"))
json.dump(srcs, open(ROOT / "site/sources.json", "w"), separators=(",", ":"))
n_est = sum(len(r["est"]) for r in recs)
print(len(recs), "countries;", n_est, "estimated values of", len(recs) * len(FIELDS))
print("bytes:", (ROOT / "site/countries.json").stat().st_size)
