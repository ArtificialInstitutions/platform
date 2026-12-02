"""Assemble the full engine and the 2025 starting world.

    from world_engine.build import build_world
    world = build_world(seed=7)
    world.submit("FRA", {"policies": [{"block": "carbon_price", "setting": 80}]})
    world.run(100)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Mapping

import numpy as np

from .data import FieldProvenance, load_starting_state
from .engine import Engine
from .params import ParameterLibrary
from .policy import Catalogue, PolicyModule
from .modules import (Climate, Conflict, Demography, Distribution, Economy, Education, Energy, Institutions,
                      PublicFinance, Record, Wellbeing)
from .modules.common import logit
from .modules import cohort
from .modules.fields import SCIENCE_FIELDS
from .modules.society import fit_survey_link
from .policy.catalogue import INSTITUTION_INDICES
from .schema import BASE_SCHEMA
from .science import DEFAULT, Science, load_science, load_start
from .state import WorldState
from .world import World

LIBRARY = Path(__file__).parent / "library"

# The starting state is the data for 2025, so the first year a world simulates is 2026 and a century ends in 2125.
# Until 28 November 2026 the first simulated year was labelled 2025: every yearly figure carried the label of the
# year before (world population "in 2025" was the UN's figure for 2026), and comparisons with data were a year off.
FIRST_YEAR = 2026

# Estimated nuclear warheads, SIPRI Yearbook 2025 (general knowledge, to verify).
NUCLEAR_WARHEADS = {"RUS": 5459, "USA": 5177, "CHN": 600, "FRA": 290, "GBR": 225, "IND": 180, "PAK": 170,
                    "ISR": 90, "PRK": 50}


def build_engine(science: Science | str = DEFAULT, catalogue: Catalogue | None = None, strict: bool = False) -> Engine:
    sci = load_science(science) if isinstance(science, str) else science
    cat = catalogue or Catalogue.load()
    groups = {c: r["groups"] for c, r in load_start()["countries"].items()}
    policy = PolicyModule(cat, groups)
    modules = [policy, Demography(sci), Education(), Economy(sci), PublicFinance(sci), Distribution(sci),
               Energy(sci), Climate(sci), Institutions(sci), Wellbeing(sci), Conflict(sci), Record()]
    schema = BASE_SCHEMA.extended([*SCIENCE_FIELDS, *policy.fields])
    engine = Engine(modules, schema, strict=strict)
    engine.science, engine.catalogue, engine.policy = sci, cat, policy
    return engine


def build_library(engine: Engine) -> ParameterLibrary:
    names = {p.name for p in engine.parameters()}
    sci, cat = engine.science, engine.catalogue
    # the version carries a fingerprint of both files, so a world saved with one library or catalogue is never
    # continued or replayed with another that kept its name but changed its numbers; and a fingerprint of every
    # parameter the engine uses, wherever it is written, because some ranges live in the modules' code
    joint = sci.joint_for(names)
    h = hashlib.sha256()
    for p in sorted(engine.parameters(), key=lambda p: p.name):
        h.update(repr((p.name, p.unit, float(p.low), float(p.central), float(p.high), p.grade.value,
                       p.distribution)).encode())
    for g in sorted(joint, key=lambda g: g.name):
        h.update(repr((g.name, g.names)).encode() + np.ascontiguousarray(g.rows, dtype=float).tobytes())
    return ParameterLibrary(f"{sci.version}@{sci.digest}+{cat.version}@{cat.digest}+numbers@{h.hexdigest()[:12]}",
                            engine.parameters(), joint)


def starting_state(engine: Engine) -> tuple[WorldState, dict[str, FieldProvenance]]:
    groups = {c: [g["name"] for g in r["groups"]] for c, r in load_start()["countries"].items() if r["groups"]}
    state, prov = load_starting_state(engine.schema, identities=groups)
    start = load_start()["countries"]
    a = state.arrays
    n = len(state.countries)
    codes = state.countries

    def fill(field, values, source, estimated=None):
        a[field][...] = values
        prov[field] = FieldProvenance(source, np.zeros(n, bool) if estimated is None else np.asarray(estimated))

    vdem = "V-Dem v16 (2025); predicted for the 21 small states it does not cover"
    for idx in ("polyarchy", "physical_integrity", "free_expression", "judicial_constraints"):
        fill(idx, [start[c][idx] for c in codes], vdem, [idx in start[c]["est"] for c in codes])
    fert = np.array([start[c]["fertility"] for c in codes])
    fill("fertility", fert, "V-Dem v16 external data (UN WPP via Gapminder)", ["fertility" in start[c]["est"] for c in codes])
    fill("fertility_path", fert, prov["fertility"].source, prov["fertility"].estimated)
    past = np.array([start[c]["fertility_past"] for c in codes])  # column k-1 = k years ago
    fill("fertility_trend", (past[:, 0] - past[:, 5]) / 5.0, "Fertility change 2019-2024")
    fert_hist = np.array([start[c]["history"]["fertility"] for c in codes])
    le_hist = np.array([start[c]["history"]["life_expectancy"] for c in codes])
    accounts = json.loads((LIBRARY / "accounts-2025.json").read_text())
    taken = accounts["revenue_percent_of_gdp"]
    typical = float(np.median(list(taken.values())))
    fill("revenue_start", [taken.get(c, typical) for c in codes], accounts["source"] + "; the median where missing",
         [c not in taken for c in codes])
    wpp = json.loads((LIBRARY / "median-age-2025.json").read_text())
    medians, moved = wpp["median_age"], wpp["net_migration_per_1000"]
    measured = np.array([medians.get(c, np.nan) for c in codes])
    # net migration as the UN projects it for the next ten years; where it has none, the first year takes the gap between
    # population growth and natural growth, as before
    fill("migration_rate", np.clip([moved.get(c, np.nan) / 1000.0 for c in codes], -0.03, 0.03),
         "UN WPP 2024, medium variant: net migration rate, mean of 2026 to 2035", [c in moved for c in codes])
    fill("age_population", cohort.tilt_to_median(cohort.rebuild(fert_hist, le_hist, a["population"]), measured),
         "Rebuilt from fertility and life expectancy 1950-2025 (V-Dem external data), tilted to the median age "
         "of 2025 and scaled to the 2025 population (UN WPP 2024); see modules/cohort.py",
         [("fertility_history" in start[c]["est"]) for c in codes])
    young = a["age_population"][:, :15].sum(axis=1) / a["population"]
    fill("share_under_15", young, prov["age_population"].source)
    fill("share_65_plus", a["age_population"][:, 65:].sum(axis=1) / a["population"], prov["age_population"].source)
    fill("life_expectancy_path", a["life_expectancy"].copy(), prov["life_expectancy"].source)
    fill("schooling_path", a["schooling"].copy(), prov["schooling"].source)
    fill("resource_share", [start[c]["resource_share"] for c in codes], "V-Dem resource income over Maddison income",
         ["resource_share" in start[c]["est"] for c in codes])
    fill("coup_recent_start", [start[c]["coup_recent"] for c in codes], "V-Dem coup attempts 2022-2024")
    fill("nuclear_warheads", [NUCLEAR_WARHEADS.get(c, 0) for c in codes], "SIPRI Yearbook 2025 (general knowledge)")
    fill("military_spending_start", a["military_spending"].copy(), prov["military_spending"].source)
    fill("gini_start", a["gini"].copy(), prov["gini"].source)
    fill("homicide_start", a["homicide_rate"].copy(), prov["homicide_rate"].source)
    fill("survey_link", fit_survey_link(a["gdp_pc"], a["gini"], a["extreme_poverty"]),
         "Fitted to World Bank PIP poverty in 2025; NaN where poverty is too low to fit")
    for idx in INSTITUTION_INDICES:
        fill(f"anchor:{idx}", logit(a[idx]), f"2025 value of {idx}")
        fill(f"latent:{idx}", logit(a[idx]), f"2025 value of {idx}")
    ratio = engine.science["economy.income_unit_ratio"].central
    fill("income_2011", a["gdp_pc"] / ratio, "World Bank income converted to Maddison 2011 dollars")
    fill("carbon_intensity_path", a["co2_pc"] / a["gdp_pc"], "Global Carbon Budget over World Bank income")
    fill("world_co2", float(np.sum(a["co2_pc"] * a["population"]) / 1e9), "Sum over countries")
    fill("cumulative_co2", engine.science.tables["climate"]["cumulative_co2_2025_gt"], "Global Carbon Budget via OWID")
    fill("warming", engine.science["climate.start_warming"].central, "WMO and Copernicus (general knowledge)")

    ucdp = "UCDP Georeferenced Event Dataset 26.1"
    civil = np.array([start[c]["civil_war"] for c in codes], dtype=bool)
    fill("civil_war", civil.astype(float), f"{ucdp}: 1,000 or more state-based battle deaths in 2025, still fighting "
         "in October-December")
    fill("war_years", np.array([start[c]["war_years"] for c in codes], dtype=float), f"{ucdp}: consecutive war years")
    war_deaths = np.array([start[c]["war_deaths_2025"] for c in codes])
    fill("war_intensity", np.where(civil, war_deaths / a["population"] * 1e5, 0.0), f"{ucdp}: 2025 battle deaths")
    fill("conflict_death_rate", np.array([start[c]["conflict_deaths_2025"] for c in codes]) / a["population"] * 1e5,
         f"{ucdp}: all organised violence in 2025")
    last = np.array([start[c]["last_civil_war"] or 1946 for c in codes], dtype=float)
    fill("years_since_war", np.where(civil, 0.0, 2025 - last), "V-Dem civil war to 1988, UCDP from 1989")
    for x, y in load_start()["interstate_wars"]:
        i, j = state.index[x], state.index[y]
        a["interstate_war"][i, j] = a["interstate_war"][j, i] = 1
    prov["interstate_war"] = FieldProvenance(f"{ucdp}: pairs of governments with 1,000 or more battle deaths in "
                                             "2025, still fighting in October-December", np.zeros(n, bool))
    fill("interstate_wars", a["interstate_war"].sum(axis=1), prov["interstate_war"].source)
    fill("excluded_share", [start[c]["excluded_share"] for c in codes], "Ethnic Power Relations 2021 (latest year)")
    fill("excluded_now", a["excluded_share"].copy(), prov["excluded_share"].source)

    weo = "IMF World Economic Outlook, October 2026"
    debt = np.array([np.nan if start[c]["imf_debt"] is None else start[c]["imf_debt"] for c in codes])
    no_debt = np.isnan(debt)
    debt = np.where(no_debt, np.nanmedian(debt), debt)
    fill("debt_start", debt, f"{weo}: general government gross debt 2025; median where missing", no_debt)
    fill("debt", debt.copy(), prov["debt_start"].source, no_debt)
    pb = np.array([0.0 if start[c]["imf_primary_balance"] is None else start[c]["imf_primary_balance"] for c in codes])
    fill("primary_balance_start", pb, f"{weo}: primary balance 2025; 0 where missing")
    fill("primary_balance", pb.copy(), prov["primary_balance_start"].source)
    fill("budget_inherited", pb.copy(), prov["primary_balance_start"].source)
    fill("debt_shadow", debt.copy(), prov["debt_start"].source, no_debt)
    ri = np.array([np.nan if start[c]["real_interest"] is None else start[c]["real_interest"] for c in codes])
    ri = np.where(np.isnan(ri), engine.science.params.get("public_finance.real_rate").central
                  if "public_finance.real_rate" in engine.science.params else 0.015, ri)
    fill("real_interest_start", ri, f"{weo}: interest paid over last year's debt, less inflation 2023-2025")
    fill("real_interest", ri.copy(), prov["real_interest_start"].source)
    fill("real_interest_shadow", ri.copy(), prov["real_interest_start"].source)
    outlook = np.array([np.nan if start[c]["growth_outlook"] is None else start[c]["growth_outlook"] for c in codes])
    fill("growth_outlook", outlook, f"{weo}: projected growth of income per person, 2025-2030")
    fill("record:democracy", (a["polyarchy"] >= 0.5).astype(float), "Derived")
    for field, source in (("record:income_start", "gdp_pc"), ("record:income_peak", "gdp_pc"),
                          ("record:poverty_start", "extreme_poverty"), ("record:poverty_low", "extreme_poverty")):
        fill(field, a[source].copy(), "Derived")
    return state, prov


def build_world(seed: int, params: str | Mapping[str, float] = "draw", engine: Engine | None = None,
                keep_snapshots: bool = True, governed: tuple[str, ...] = ()) -> World:
    """A world loaded with the data for 2025, whose first simulated year is 2026.
    params: "draw" (this world's own draw), "central", or explicit values.
    governed: the countries a government in a match decides for. Nothing answers the debt their own programme
    makes (decision 141)."""
    engine = engine or build_engine()
    library = build_library(engine)
    state, _ = starting_state(engine)
    for c in governed:
        state["governed"][state.index[c]] = 1.0
    values = None if params == "draw" else library.central() if params == "central" else dict(params)
    return World(engine, state, library, seed=seed, start_year=FIRST_YEAR, params=values, keep_snapshots=keep_snapshots)
