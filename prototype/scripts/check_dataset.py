"""Sanity checks for the assembled dataset.

1. Known global figures (world population, life expectancy, HDI) against published values.
2. Cross-source consistency: values transcribed from Our World in Data are compared with
   independent series that came as raw files (V-Dem's external variables, OWID CO2 dataset GDP),
   to catch transcription errors.
3. Range checks per indicator.
"""
import csv, json, math, statistics, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
C = {c["code"]: c for c in json.load(open(ROOT / "data/countries.json"))}
A = json.load(open(ROOT / "data/aggregates.json"))
problems = []

def v(code, k):
    return C[code]["indicators"].get(k, {}).get("value")

print("== Global figures ==")
w = A["World"]
print(f"World population: {w['population']['value']/1e9:.2f} bn (UN WPP 2024: about 8.2 bn in 2025)")
print(f"World life expectancy (pop-weighted): {w['life_expectancy']['value']:.1f} (UN WPP 2024 world 2023: about 73)")
print(f"World HDI (pop-weighted): {w['hdi']['value']:.3f} (UNDP world 2023: about 0.756)")
print(f"Extreme poverty, surveyed countries: {w['extreme_poverty_pct']['value']:.1f}% covering {w['extreme_poverty_pct']['population_coverage']:.0%} of people")
print(f"Conflict deaths 2024: {w['conflict_deaths']['value']:,.0f}")

# 2. cross-source: our life expectancy vs V-Dem e_pelifeex; our GDP vs OWID CO2 dataset GDP per capita (Maddison)
vd = {}
for r in csv.DictReader(open(ROOT / "data/raw/github/vdem_1990plus.csv")):
    if r["e_pelifeex"]:
        vd[r["country_text_id"]] = (int(float(r["year"])), float(r["e_pelifeex"]))
diffs = []
for code, (yr, le) in vd.items():
    ours = v(code, "life_expectancy") if code in C else None
    if ours is None:
        continue
    d = ours - le
    diffs.append(d)
    if abs(d) > 8:
        problems.append(f"life_expectancy {code}: ours {ours:.1f} vs V-Dem/Clio {le:.1f} ({yr})")
print(f"\nLife expectancy vs V-Dem external series: n={len(diffs)}, median diff {statistics.median(diffs):+.1f} years")

gdp_m = {}
for r in csv.DictReader(open(ROOT / "data/raw/github/owid-co2-data.csv")):
    if r["iso_code"] in C and r["gdp"] and r["population"]:
        y = int(r["year"])
        if y >= gdp_m.get(r["iso_code"], (0,))[0]:
            gdp_m[r["iso_code"]] = (y, float(r["gdp"]) / float(r["population"]))
pairs = [(math.log(v(c, "gdp_pc_ppp")), math.log(g)) for c, (y, g) in gdp_m.items() if v(c, "gdp_pc_ppp")]
xs, ys = zip(*pairs)
r = statistics.correlation(xs, ys)
print(f"log GDP pc (World Bank, transcribed) vs log GDP pc (Maddison, raw file): r={r:.3f}, n={len(pairs)}")
ratios = sorted((v(c, "gdp_pc_ppp") / g, c) for c, (y, g) in gdp_m.items() if v(c, "gdp_pc_ppp"))
med = statistics.median(x for x, _ in ratios)
for ratio, c in ratios:
    if ratio / med > 2.5 or ratio / med < 0.4:
        problems.append(f"gdp_pc_ppp {c}: World Bank/Maddison ratio {ratio:.2f} vs median {med:.2f} (Maddison year {gdp_m[c][0]})")

# HDI should track life expectancy, schooling and income
pairs = [(v(c, "hdi"), v(c, "life_expectancy")) for c in C if v(c, "hdi") and v(c, "life_expectancy")]
print(f"HDI vs life expectancy: r={statistics.correlation(*zip(*pairs)):.3f}")

# 3. ranges
RANGES = {"hdi": (0.3, 1), "life_expectancy": (45, 90), "life_satisfaction": (0, 10), "gdp_pc_ppp": (500, 200000),
          "extreme_poverty_pct": (0, 100), "gini": (0.2, 0.7), "homicide_rate": (0, 80), "military_pct_gdp": (0, 45),
          "schooling_years": (1, 15), "trade_pct_gdp": (0, 400), "co2_per_capita": (0, 60)}
for k, (lo, hi) in RANGES.items():
    for c in C:
        x = v(c, k)
        if x is not None and not (lo <= x <= hi):
            problems.append(f"range {k} {c}: {x}")

print("\n== Flags to review ==" if problems else "\nNo flags.")
for p in problems:
    print(" -", p)
