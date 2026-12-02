"""Demography v0: fertility, life expectancy, and population by single year of age.

Population is projected by the cohort-component method (see cohort.py), from
an age structure rebuilt from 1950-2025 history. Fertility and life expectancy
paths are estimated in science/estimate/demography.py; see
science/reports/validation.md.

- Fertility follows the historical pace at its level (the 'hump') blended with
  the country's own recent trend, which fades. Once fertility is below
  replacement (2.1 children) the transition is over, history says little about
  what follows and the future is disputed: there fertility drifts towards a
  contested long-run level (UN: slow recovery to about 1.75; recent history:
  further decline) over a few decades, plus the country's fading trend. The
  drift works both ways: countries below the level recover, countries above it
  keep falling.
- Life expectancy gains follow the historical pace at its level. Above 85,
  where no country has been for long, gains are scaled by a contested factor
  (Vaupel: the frontier keeps moving; Olshansky: limits are near).
- Net migration starts at each country's 2025 gap between real population
  growth and births minus deaths, and fades. Policy can add or remove
  migrants. Wars and nuclear strikes kill across all ages.
"""
from __future__ import annotations

import numpy as np

from ..module import Module, Slot
from ..params import Grade
from ..science import Science
from . import cohort
from .common import binned, design

POST_TRANSITION = 2.1  # replacement fertility: below it, the long-run level takes over from the historical pace
FLOOR = 0.7  # the lowest national fertility on record (South Korea, 2023)
FRONTIER = 85.0


class Demography(Module):
    name = "demography"
    slot = Slot.DEMOGRAPHY
    reads = frozenset({"channel:fertility", "channel:life_expectancy", "channel:population_growth",
                       "conflict_death_rate", "nuclear_deaths_share", "gdp_pc", "civil_war"})
    writes = frozenset({"population", "population_growth", "fertility", "fertility_path", "fertility_trend",
                        "life_expectancy", "life_expectancy_path", "income_peak", "migration_rate", "age_population",
                        "share_under_15", "share_65_plus", "birth_rate", "death_rate"})

    def __init__(self, science: Science):
        t = science.tables["demography"]
        self.fert_edges = np.asarray(t["fertility_edges"])
        self.fert_change = np.asarray(t["fertility_change"])
        self.weights = np.asarray(t["fertility_weights"])
        self.le_edges = np.asarray(t["life_expectancy_edges"])
        self.le_gain = np.asarray(t["life_expectancy_gain"])
        self.parameters = (science["demography.low_fertility_target"],
                           design("demography.low_fertility_years", "years", 15.0, 30.0, 60.0,
                                  "How fast fertility below replacement approaches its long-run level. Design range.",
                                  "Time for fertility below replacement to close two thirds of its gap to the long-run level"),
                           design("demography.frontier_gain_share", "share of the historical gain", 0.2, 0.6, 1.0,
                                  "Above 85 years there is almost no history. Oeppen and Vaupel (2002) find record "
                                  "life expectancy rising steadily; Olshansky et al. (2024) argue gains are slowing. "
                                  "UN WPP 2024 projects slowing gains.", "Gain in life expectancy above 85 as a share "
                                  "of the gain at 80-85", grade=Grade.CONTESTED),
                           design("demography.collapse_effect", "years per log point", 1.0, 2.0, 5.0,
                                  "Life expectancy falls when income falls far below its earlier peak: Russia "
                                  "lost five years between 1990 and 1994 (Shkolnikov, McKee and Leon 2001), while "
                                  "Cuba and Greece lost little, and most of what moves mortality is not income "
                                  "(Cutler, Deaton and Lleras-Muney 2006). The project's own estimate on its "
                                  "panel, 1960 to 2019 (science/estimate/life_expectancy_shocks.py): for each "
                                  "log point of income below the peak, 1.2 years in ordinary years, 1.8 over "
                                  "five-year spans and 5.2 with the years of mass killing counted. The two "
                                  "studies are cited from memory, to verify. Contested.",
                                  "Years of life expectancy lost for each log point of income below its peak",
                                  grade=Grade.CONTESTED),
                           design("demography.civil_war_effect", "years", -1.0, -0.7, -0.3,
                                  "Life expectancy during a civil war, beyond the deaths in battle that the "
                                  "conflict module counts: disease, hunger and lost care (Ghobarah, Huth and "
                                  "Russett 2003, from memory, to verify). The project's own estimate on its "
                                  "panel, same script: 0.3 to 0.9 years lower in the year a civil war begins.",
                                  "Change in life expectancy while a civil war lasts", grade=Grade.MODERATE),
                           design("demography.migration_half_life", "years", 10.0, 20.0, 40.0,
                                  "How fast each country's 2025 net migration fades. Design choice until the "
                                  "migration module.", "Half-life of 2025 net migration"),
                           design("demography.trend_memory", "years", 3.0, 5.0, 10.0,
                                  "Memory of the fertility trend, as in the estimation (5 years).",
                                  "Years over which a country's own fertility trend fades"))

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        f_path, trend = st["fertility_path"].copy(), st["fertility_trend"].copy()
        typical = binned(f_path, self.fert_edges, self.fert_change)
        change = self.weights[0] * typical + self.weights[1] * trend
        pull = (p["demography.low_fertility_target"] - f_path) / p["demography.low_fertility_years"]
        change = np.where(f_path < POST_TRANSITION, self.weights[1] * trend + pull, change)
        f_path = np.clip(f_path + change, FLOOR, 8.5)
        trend = trend + (change - trend) / p["demography.trend_memory"]
        fertility = np.clip(f_path + st["channel:fertility"], FLOOR, 8.5)

        le_path = st["life_expectancy_path"]
        gain = binned(le_path, self.le_edges, self.le_gain)
        gain = np.where(le_path >= FRONTIER, gain * p["demography.frontier_gain_share"], gain)
        le_path = le_path + gain
        # an economic collapse and a civil war cost years of life while they last (before 3 December 2026
        # life expectancy rose through both: the first full test)
        peak = np.fmax(st["income_peak"], st["gdp_pc"])
        below = np.log(st["gdp_pc"] / peak)  # zero or less
        hard = p["demography.collapse_effect"] * below + p["demography.civil_war_effect"] * (st["civil_war"] > 0)
        le = np.clip(le_path + st["channel:life_expectancy"] + hard, 20.0, 105.0)
        st["income_peak"] = peak

        pop = st["age_population"]
        total = pop.sum(axis=1)
        new, born, died = cohort.advance(pop, fertility, le)
        natural = np.log(np.maximum(new.sum(axis=1), 1.0) / np.maximum(total, 1.0))
        mig = st["migration_rate"]
        if np.isnan(mig).any():  # first year of this world: 2025 net migration is the gap to natural growth
            mig = np.where(np.isnan(mig), np.clip(st["population_growth"] - natural, -0.03, 0.03), mig)
        killed = np.clip(st["conflict_death_rate"] / 1e5 + st["nuclear_deaths_share"], 0.0, 0.9)
        new = new * (1.0 - killed)[:, None]
        moving = (mig + st["channel:population_growth"]) * total
        new = np.maximum(new + moving[:, None] * cohort.MIGRANT_PROFILE[None, :], 0.0)

        after = new.sum(axis=1)
        st["age_population"] = new
        st["population_growth"] = np.log(np.maximum(after, 1.0) / np.maximum(total, 1.0))
        st["population"] = after
        st["migration_rate"] = mig * 0.5 ** (1.0 / p["demography.migration_half_life"])
        st["share_under_15"] = new[:, :15].sum(axis=1) / np.maximum(after, 1.0)
        st["share_65_plus"] = new[:, 65:].sum(axis=1) / np.maximum(after, 1.0)
        st["birth_rate"] = born / np.maximum(total, 1.0) * 1000.0
        st["death_rate"] = (died / np.maximum(total, 1.0) + killed) * 1000.0
        st["fertility"], st["fertility_path"], st["fertility_trend"] = fertility, f_path, trend
        st["life_expectancy"], st["life_expectancy_path"] = le, le_path
