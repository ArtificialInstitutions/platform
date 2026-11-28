"""Build the country-year panel the engine's equations are estimated from.

Sources (downloaded by fetch_raw.sh into raw/):
- V-Dem v16 country-year dataset (Coppedge et al.), including its external
  variables: Maddison/Fariss income, life expectancy, fertility, education,
  civil war, internal armed conflict, coups (Powell & Thyne).
- Our World in Data CO2 and energy datasets (Global Carbon Budget, Maddison
  Project GDP, Energy Institute).

Output: data/panel.csv (one row per country and year, 1950-2025) and
data/world.csv (world totals per year).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
import raw_manifest

HERE = Path(__file__).parent
RAW = HERE / "raw"
OUT = HERE / "data"

VDEM = {
    "v2x_polyarchy": "polyarchy",
    "v2x_libdem": "liberal_democracy",
    "v2x_partipdem": "participatory_democracy",
    "v2x_civlib": "civil_liberties",
    "v2x_clphy": "physical_integrity",
    "v2x_freexp_altinf": "free_expression",
    "v2x_rule": "rule_of_law",
    "v2x_corr": "political_corruption",
    "v2x_jucon": "judicial_constraints",
    "e_pelifeex": "life_expectancy",
    "e_miferrat": "fertility",
    "e_peaveduc": "education_years",
    "e_civil_war": "civil_war",
    "e_miinteco": "internal_conflict",
    "e_pt_coup": "coup",
    "e_pt_coup_attempts": "coup_attempts",
    "e_total_resources_income_pc": "resource_income_pc",
    "e_gdppc": "gdp_pc_vdem",
    "e_pop": "population_vdem",
    "e_regiongeo": "region",
}
OWID = {
    "population": "population",
    "gdp": "gdp",
    "co2": "co2_mt",
    "co2_per_capita": "co2_pc",
    "co2_per_gdp": "co2_per_gdp",
    "energy_per_gdp": "energy_per_gdp",
}
ENERGY = {"low_carbon_share_energy": "low_carbon_share_energy", "fossil_share_energy": "fossil_share_energy"}
# V-Dem units that are not countries in our dataset, or duplicate one
DROP = {"PSG", "ZZB", "SML"}


def main(start=1950):
    raw_manifest.check()  # the raw files must be the recorded ones
    vdem = pyreadr.read_r(RAW / "vdem.RData")["vdem"]
    v = vdem[["country_text_id", "year", *VDEM]].rename(columns={"country_text_id": "code", **VDEM})
    v = v[(v.year >= start) & ~v.code.isin(DROP)].copy()
    v["year"] = v.year.astype(int)

    co2 = pd.read_csv(RAW / "owid-co2-data.csv")
    world = co2[co2.country == "World"][["year", "population", "gdp", "co2", "cumulative_co2",
                                         "total_ghg", "temperature_change_from_co2",
                                         "temperature_change_from_ghg"]]
    c = co2[co2.iso_code.notna() & (co2.iso_code.str.len() == 3) & (co2.year >= start)]
    c = c[["iso_code", "year", *OWID]].rename(columns={"iso_code": "code", **OWID})

    en = pd.read_csv(RAW / "owid-energy-data.csv")
    e = en[en.iso_code.notna() & (en.year >= start)][["iso_code", "year", *ENERGY]].rename(
        columns={"iso_code": "code", **ENERGY})
    for k in ENERGY.values():
        e[k] = e[k] / 100

    p = v.merge(c, on=["code", "year"], how="outer").merge(e, on=["code", "year"], how="left")
    p["gdp_pc"] = p.gdp / p.population  # Maddison Project, 2011 international dollars
    p = p.drop(columns=["gdp"]).sort_values(["code", "year"]).reset_index(drop=True)
    p = p[p.year <= 2025]
    OUT.mkdir(exist_ok=True)
    p.to_csv(OUT / "panel.csv", index=False, float_format="%.6g")
    world[(world.year >= 1850)].to_csv(OUT / "world.csv", index=False, float_format="%.6g")
    cover = p.notna().groupby(p.year // 10 * 10).mean().round(2).T
    print(f"{len(p)} rows, {p.code.nunique()} countries, {p.year.min()}-{p.year.max()}")
    print(cover.to_string())


if __name__ == "__main__":
    main()
