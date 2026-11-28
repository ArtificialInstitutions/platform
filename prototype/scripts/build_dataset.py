"""Assemble the starting-state dataset for the AI World simulation.

Reads raw files from data/raw/, writes:
  data/countries.json      one record per country: meta + indicators (value, year, source)
  data/aggregates.json     continent and world aggregates (population-weighted) with coverage
  data/countries.csv       flat table for inspection
  data/vdem_timeseries.csv V-Dem indices 1990-2025 (for backtesting)
  data/emissions_timeseries.csv population/GDP/CO2/energy 1990-latest (for backtesting)
  data/world-110m.json     map geometry (Natural Earth via world-atlas)
  data/coverage.md         what is covered and what is missing
"""
import csv, json, math, shutil, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data"

# ---------- country universe ----------
wc = json.load(open(RAW / "npm/world-countries-5.1.0/package/countries.json"))
EXTRA = {"PSE", "TWN", "UNK"}  # Palestine, Taiwan, Kosovo: not UN members but governed separately
countries = {}
for c in wc:
    if not (c.get("unMember") or c["cca3"] in EXTRA) or c["cca3"] == "VAT":
        continue
    region, sub = c["region"], c.get("subregion", "")
    if region == "Americas":
        continent = "South America" if sub == "South America" else "North America"
    else:
        continent = region
    countries[c["cca3"]] = {
        "code": c["cca3"],
        "name": c["name"]["common"],
        "continent": continent,
        "subregion": sub,
        "borders": [b for b in c.get("borders", [])],
        "latlng": c.get("latlng"),
        "area_km2": c.get("area"),
        "iso_numeric": c.get("ccn3"),
        "indicators": {},
    }
for c in countries.values():
    c["borders"] = [b for b in c["borders"] if b in countries]

def put(code, key, value, year, source):
    if code in countries and value not in (None, "") and not (isinstance(value, float) and math.isnan(value)):
        countries[code]["indicators"][key] = {"value": round(float(value), 4), "year": int(year), "source": source}

# ---------- OWID latest-value extracts ----------
OWID_FILES = {
    "hdi": ("hdi.csv", "undp_hdr"),
    "life_expectancy": ("life_expectancy.csv", "un_wpp"),
    "life_satisfaction": ("happiness.csv", "whr"),
    "gdp_pc_ppp": ("gdp_per_capita_ppp.csv", "wb_wdi_gdp"),
    "extreme_poverty_pct": ("extreme_poverty.csv", "wb_pip"),
    "gini": ("gini.csv", "wb_pip"),
    "homicide_rate": ("homicide_rate.csv", "unodc"),
    "military_pct_gdp": ("military_spending.csv", "sipri"),
    "schooling_years": ("schooling_years.csv", "education_years"),
    "trade_pct_gdp": ("trade_openness.csv", "wb_wdi_trade"),
}
for key, (fname, src) in OWID_FILES.items():
    for r in csv.DictReader(open(RAW / "owid" / fname)):
        val = list(r.values())[2]
        put(r["code"], key, val, r["year"], src)

# conflict deaths: absent from the UCDP list means no recorded conflict deaths in 2024
deaths = {r["code"]: (r["conflict_deaths"], r["year"]) for r in csv.DictReader(open(RAW / "owid/conflict_deaths.csv"))}
for code in countries:
    v, y = deaths.get(code, (0, 2024))
    put(code, "conflict_deaths", v, y, "ucdp")

# ---------- OWID CO2 + energy (GitHub, full series) ----------
def latest_series(path, cols):
    latest, series = {}, {}
    for r in csv.DictReader(open(path)):
        code = r["iso_code"]
        if code not in countries:
            continue
        y = int(r["year"])
        for col in cols:
            v = r.get(col, "")
            if v == "":
                continue
            if y >= latest.get((code, col), (0, None))[0]:
                latest[(code, col)] = (y, float(v))
        if y >= 1990:
            series.setdefault((code, y), {}).update({c: r.get(c, "") for c in cols})
    return latest, series

co2_cols = ["population", "gdp", "co2_per_capita", "consumption_co2_per_capita", "ghg_per_capita", "co2"]
co2_latest, co2_series = latest_series(RAW / "github/owid-co2-data.csv", co2_cols)
en_cols = ["energy_per_capita", "renewables_share_energy", "low_carbon_share_energy", "fossil_share_energy", "low_carbon_share_elec"]
en_latest, en_series = latest_series(RAW / "github/owid-energy-data.csv", en_cols)

for (code, col), (y, v) in co2_latest.items():
    if col == "population":
        put(code, "population", v, y, "un_wpp")
    elif col in ("co2_per_capita", "consumption_co2_per_capita", "ghg_per_capita"):
        put(code, col, v, y, "gcp")
for (code, col), (y, v) in en_latest.items():
    put(code, col, v, y, "energy_institute")

# ---------- V-Dem v16 ----------
VDEM = {
    "v2x_polyarchy": "electoral_democracy",
    "v2x_libdem": "liberal_democracy",
    "v2x_partipdem": "participatory_democracy",
    "v2x_delibdem": "deliberative_democracy",
    "v2x_egaldem": "egalitarian_democracy",
    "v2x_civlib": "civil_liberties",
    "v2x_freexp_altinf": "freedom_of_expression",
    "v2x_rule": "rule_of_law",
    "v2x_corr": "political_corruption",
    "v2x_gender": "womens_political_empowerment",
}
vrows = list(csv.DictReader(open(RAW / "github/vdem_1990plus.csv")))
vmax = max(int(float(r["year"])) for r in vrows)
for r in vrows:
    if int(float(r["year"])) != vmax:
        continue
    code = r["country_text_id"]
    code = {"XKX": "UNK", "PSG": "PSE", "PSW": "PSE"}.get(code, code)
    for col, key in VDEM.items():
        if r.get(col, "") != "" and key not in countries.get(code, {}).get("indicators", {}):
            put(code, key, r[col], vmax, "vdem")
with open(OUT / "vdem_timeseries.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["code", "year"] + list(VDEM.values()))
    for r in vrows:
        w.writerow([r["country_text_id"], int(float(r["year"]))] + [r.get(c, "") for c in VDEM])

with open(OUT / "emissions_timeseries.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["code", "year"] + co2_cols + en_cols)
    for (code, y) in sorted(set(co2_series) | set(en_series)):
        a, b = co2_series.get((code, y), {}), en_series.get((code, y), {})
        w.writerow([code, y] + [a.get(c, "") for c in co2_cols] + [b.get(c, "") for c in en_cols])

# derived: conflict death rate per 100k
for c in countries.values():
    ind = c["indicators"]
    if "conflict_deaths" in ind and "population" in ind and ind["population"]["value"] > 0:
        ind["conflict_death_rate"] = {"value": round(ind["conflict_deaths"]["value"] / ind["population"]["value"] * 1e5, 3),
                                      "year": ind["conflict_deaths"]["year"], "source": "ucdp"}

# ---------- aggregates ----------
SUM = {"conflict_deaths"}
SKIP = {"population"}
def aggregate(members):
    pop_total = sum(c["indicators"].get("population", {}).get("value", 0) for c in members)
    agg = {"population": {"value": pop_total, "countries": len(members)}}
    keys = sorted({k for c in members for k in c["indicators"]} - SKIP)
    for k in keys:
        num = den = covered = 0
        for c in members:
            i = c["indicators"]
            if k in i and "population" in i:
                p = i["population"]["value"]
                if k in SUM:
                    num += i[k]["value"]
                else:
                    num += i[k]["value"] * p
                    den += p
                covered += p
        if covered == 0:
            continue
        val = num if k in SUM else num / den
        agg[k] = {"value": round(val, 4), "population_coverage": round(covered / pop_total, 3)}
    # derived extreme-poverty headcount (people), only where surveyed
    return agg

groups = {}
for c in countries.values():
    groups.setdefault(c["continent"], []).append(c)
aggregates = {name: aggregate(m) for name, m in sorted(groups.items())}
aggregates["World"] = aggregate(list(countries.values()))

# ---------- sources ----------
sources = json.load(open(ROOT / "data/sources.json"))
for c in countries.values():
    for k, v in c["indicators"].items():
        assert v["source"] in sources, (k, v["source"])

# ---------- write ----------
json.dump(sorted(countries.values(), key=lambda c: c["code"]), open(OUT / "countries.json", "w"), indent=1)
json.dump(aggregates, open(OUT / "aggregates.json", "w"), indent=1)
keys = sorted({k for c in countries.values() for k in c["indicators"]})
with open(OUT / "countries.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["code", "name", "continent"] + keys + [k + "_year" for k in keys])
    for c in sorted(countries.values(), key=lambda c: c["code"]):
        i = c["indicators"]
        w.writerow([c["code"], c["name"], c["continent"]] + [i.get(k, {}).get("value", "") for k in keys] + [i.get(k, {}).get("year", "") for k in keys])
shutil.copy(RAW / "npm/world-atlas-2.0.2/package/countries-110m.json", OUT / "world-110m.json")

# coverage report
n = len(countries)
lines = [f"# Data coverage\n\n{n} countries (UN members plus Kosovo, Palestine, Taiwan).\n",
         "| Indicator | Countries | Share of world population | Years | Source |", "|---|---|---|---|---|"]
for k in keys:
    have = [c for c in countries.values() if k in c["indicators"]]
    yrs = sorted({c["indicators"][k]["year"] for c in have})
    cov = aggregates["World"].get(k, {}).get("population_coverage", 1.0 if k == "population" else "")
    src = sources[have[0]["indicators"][k]["source"]]["short"]
    lines.append(f"| {k} | {len(have)}/{n} | {cov if cov == '' else f'{cov:.0%}'} | {yrs[0]}–{yrs[-1]} | {src} |")
lines.append("\n## Countries missing most indicators\n")
miss = sorted(countries.values(), key=lambda c: len(c["indicators"]))[:25]
lines.append(", ".join(f"{c['name']} ({len(c['indicators'])}/{len(keys)})" for c in miss))
(OUT / "coverage.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
