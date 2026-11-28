"""Assemble the full engine and the 2025 starting world.

    from world_engine.build import build_world
    world = build_world(seed=7)
    world.submit("FRA", {"policies": [{"block": "carbon_price", "setting": 80}]})
    world.run(100)
"""
from __future__ import annotations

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

# Estimated nuclear warheads, SIPRI Yearbook 2025 (general knowledge, to verify).
NUCLEAR_WARHEADS = {"RUS": 5459, "USA": 5177, "CHN": 600, "FRA": 290, "GBR": 225, "IND": 180, "PAK": 170,
                    "ISR": 90, "PRK": 50}
# Wars between states under way in 2025 (UCDP; general knowledge).
INTERSTATE_2025 = [("RUS", "UKR")]
WAR_DEATHS = 1000  # battle deaths a year that count as war, as in UCDP and Correlates of War
WAR_YEARS_UNKNOWN = 5.0  # how long current wars have lasted is not in the data yet


def build_engine(science: Science | str = DEFAULT, catalogue: Catalogue | None = None, strict: bool = False) -> Engine:
    sci = load_science(science) if isinstance(science, str) else science
    cat = catalogue or Catalogue.load()
    policy = PolicyModule(cat)
    modules = [policy, Demography(sci), Education(), Economy(sci), PublicFinance(), Distribution(sci),
               Energy(sci), Climate(sci), Institutions(sci), Wellbeing(sci), Conflict(sci), Record()]
    schema = BASE_SCHEMA.extended([*SCIENCE_FIELDS, *policy.fields])
    engine = Engine(modules, schema, strict=strict)
    engine.science, engine.catalogue = sci, cat
    return engine


def build_library(engine: Engine) -> ParameterLibrary:
    names = {p.name for p in engine.parameters()}
    return ParameterLibrary(f"{engine.science.version}+{engine.catalogue.version}", engine.parameters(),
                            engine.science.joint_for(names))


def starting_state(engine: Engine) -> tuple[WorldState, dict[str, FieldProvenance]]:
    state, prov = load_starting_state(engine.schema)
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
    fill("age_population", cohort.rebuild(fert_hist, le_hist, a["population"]),
         "Rebuilt from fertility and life expectancy 1950-2025 (V-Dem external data), scaled to UN WPP 2025 "
         "population; see modules/cohort.py", [("fertility_history" in start[c]["est"]) for c in codes])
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

    deaths = a["conflict_death_rate"] * a["population"] / 1e5
    inter_parties = {c for pair in INTERSTATE_2025 for c in pair}
    civil = (deaths >= WAR_DEATHS) & ~np.isin(codes, list(inter_parties))
    fill("civil_war", civil.astype(float), "UCDP deaths of 1,000 or more a year in the starting data (includes "
         "non-state violence such as cartel wars)")
    fill("war_years", np.where(civil, WAR_YEARS_UNKNOWN, 0.0), "Not in the data yet: 5 years assumed")
    fill("war_intensity", np.where(civil, a["conflict_death_rate"], 0.0), "UCDP via the prototype")
    last = np.array([start[c]["last_civil_war"] or 1965 for c in codes], dtype=float)
    fill("years_since_war", np.where(civil, 0.0, 2025 - last), "V-Dem civil war series (ends 2006)")
    for x, y in INTERSTATE_2025:
        i, j = state.index[x], state.index[y]
        a["interstate_war"][i, j] = a["interstate_war"][j, i] = 1
    prov["interstate_war"] = FieldProvenance("UCDP (general knowledge): wars between states under way in 2025",
                                             np.zeros(n, bool))
    fill("interstate_wars", a["interstate_war"].sum(axis=1), prov["interstate_war"].source)
    fill("record:democracy", (a["polyarchy"] >= 0.5).astype(float), "Derived")
    return state, prov


def build_world(seed: int, params: str | Mapping[str, float] = "draw", engine: Engine | None = None,
                keep_snapshots: bool = True) -> World:
    """A world starting in 2025. params: "draw" (this world's own draw), "central", or explicit values."""
    engine = engine or build_engine()
    library = build_library(engine)
    state, _ = starting_state(engine)
    values = None if params == "draw" else library.central() if params == "central" else dict(params)
    return World(engine, state, library, seed=seed, start_year=2025, params=values, keep_snapshots=keep_snapshots)
