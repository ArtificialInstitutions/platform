"""Economy v0: a world frontier, and countries converging on their own steady states.

The structure of the long-run growth models behind the SSP scenarios (OECD
ENV-Growth, Dellink et al. 2017): the technology frontier grows at a contested
pace, and each country closes the gap to its own steady state at a speed
estimated from history. A country's steady state, relative to the frontier
group (the twenty richest countries of over a million people), follows its
fundamentals relative to that group, with the coefficients of the conditional
convergence regression in science/estimate/growth.py:

    growth = frontier growth
             + speed * (ln steady state - ln income net of policy gains)
             + momentum * (recent growth - frontier growth)
             + the gap between the IMF's 2025-2030 outlook (or, without one, the last ten years) and the
               model, fading
             + change in the policy push on income (channel income_level) + channel growth
             - war, debt crises, nuclear damage, change in climate damage
             + a worldwide shock + a country shock

    ln steady state = ln frontier + sum of coefficient * (country - frontier group) / speed
                      over ln life expectancy, fertility, rule of law, physical integrity, polyarchy

Policy gains on the income level are taken out of the convergence term, so
convergence does not erase them. If every country improves together, the
world grows only as fast as the frontier: relative positions move, the frontier
pace does not.
"""
from __future__ import annotations

import numpy as np

from ..module import Module, Slot
from ..params import Grade
from ..science import Science
from .common import design

FRONTIER_GROUP = 20


class Economy(Module):
    name = "economy"
    slot = Slot.ECONOMY
    reads = frozenset({"population", "growth_outlook", "income_2011", "life_expectancy", "fertility", "rule_of_law",
                       "physical_integrity", "polyarchy",
                       "channel:income_level", "channel:growth", "civil_war", "interstate_wars", "war_damage",
                       "fiscal_crisis_hit", "climate_damage"})
    writes = frozenset({"gdp_pc", "income_2011", "gdp_pc_growth", "gdp_pc_growth_recent", "growth_residual",
                        "frontier_income", "growth_spell", "passing_noise",
                        "income_shift_applied", "climate_damage_applied", "world_growth_shock", "democracy_income"})
    event_types = frozenset({"shock"})

    def __init__(self, science: Science):
        self.parameters = (*[q for q in science.prefixed("economy.") if q.name != "economy.baseline"],
                           design("economy.democracy_pace", "share of the gap closed each year", 0.04, 0.064, 0.09,
                                  "How fast income moves to the level that goes with a country's electoral "
                                  "democracy. Set so that four fifths of the long-run effect is there after 25 "
                                  "years: 16.9% of 21.24% in Acemoglu, Naidu, Restrepo and Robinson (2019), Table "
                                  "2, as read by the research session. The conversion is the project's own.",
                                  "Pace at which democracy's effect on income arrives"),
                           design("economy.frontier_growth", "per year", 0.005, 0.013, 0.025,
                                  "Income per person in the United States grew about 2% a year in 1950-2000 and 0.9% "
                                  "to 1.0% since 2000; the twenty richest large countries, the engine's own "
                                  "frontier group, 1.6% to 2.1% since 2000 (the project's panel, Maddison and World "
                                  "Bank). Gordon (2016) expects slower growth, others expect faster growth from "
                                  "automation and AI. Contested.",
                                  "Growth of the world technology frontier", grade=Grade.CONTESTED),
                           design("economy.residual_half_life", "years", 5.0, 12.0, 30.0,
                                  "How fast each country's 2025 gap between recent growth and the model fades into "
                                  "the model; calibrated starts are standard in long-run models (Hughes 2019, "
                                  "International Futures). Design choice.", "Half-life of the growth gap"),
                           design("economy.spell_persistence", "share kept each year", 0.6, 0.8, 0.9,
                                  "Growth spells last several years (Hausmann, Pritchett and Rodrik 2005: growth "
                                  "accelerations last at least eight years; Pritchett 2000). Design range.",
                                  "How much of a growth spell carries into the next year", grade=Grade.MODERATE),
                           design("economy.world_shock_tail", "probability per year", 0.01, 0.03, 0.07,
                                  "Worldwide downturns like 1975, 1982, 2009 and 2020 are rarer and deeper than "
                                  "normal shocks. Four in 60 years is 0.067 a year, the high end; the centre is "
                                  "lower because the normal ups and downs of the world already hold part of "
                                  "them. Design choice.", "Chance of a deep worldwide recession in a year"),
                           design("economy.world_shock_depth", "per year", 0.02, 0.035, 0.06,
                                  "World income per person fell by about 1.5% in 2009 and 4% in 2020 (Maddison, "
                                  "World Bank). Design range.", "Extra loss in a deep worldwide recession",
                                  grade=Grade.MODERATE))

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        n = len(st.countries)
        y = st["gdp_pc"]
        shift = st["channel:income_level"]
        x = np.column_stack([np.log(st["life_expectancy"]), st["fertility"], st["rule_of_law"],
                             st["physical_integrity"]])
        coef = np.array([p["economy.health_effect"], p["economy.fertility_effect"], p["economy.rule_of_law_effect"],
                         p["economy.physical_integrity_effect"]])
        # Democracy and income: a level that goes with the country's electoral democracy, reached at the pace
        # of the study it comes from. The 2025 world already holds each country's democracy, so only changes
        # from here on move income.
        level = p["economy.democracy_level"] * st["polyarchy"]
        held = np.where(np.isnan(st["democracy_income"]), level, st["democracy_income"])
        democracy = held + p["economy.democracy_pace"] * (level - held)
        big = st["population"] > 1e6
        ranked = np.argsort(np.where(big, y, -1.0))
        group = ranked[-FRONTIER_GROUP:]
        speed = max(-p["economy.convergence"], 1e-4)
        relative = (x - x[group].mean(axis=0)) @ coef / speed
        frontier = float(st["frontier_income"])
        if not np.isfinite(frontier) or frontier <= 0:  # first year of this world
            frontier = float(np.exp(np.log(y[group]).mean()))
        g_f = p["economy.frontier_growth"]
        gap = np.log(frontier) + relative - (np.log(y) - st["income_shift_applied"])
        model = g_f + speed * gap + p["economy.momentum"] * (st["gdp_pc_growth_recent"] - g_f)
        resid = st["growth_residual"]
        if np.isnan(resid).any():  # first year of this world: each country's gap to its recent growth
            outlook = np.where(np.isnan(st["growth_outlook"]), st["gdp_pc_growth_recent"], st["growth_outlook"])
            resid = np.where(np.isnan(resid), np.clip(outlook - model, -0.05, 0.05), resid)

        world = rng.normal(0.0, p["economy.world_shock_sd"])
        if rng.random() < p["economy.world_shock_tail"]:
            world -= p["economy.world_shock_depth"]
            ctx.emit("shock", magnitude=world, data={"kind": "world_recession"})
        # two kinds of country luck: passing ups and downs of the level, which later reverse, and growth spells
        # (miracles, lost decades) that persist for years
        # both shrink as countries get richer (estimated slopes)
        rel = np.log(st["income_2011"]) - 9.5
        own_sd = np.sqrt(max(p["economy.country_noise_sd"] ** 2 - p["economy.world_shock_sd"] ** 2, 0.0))
        own_sd = own_sd * np.exp(p["economy.noise_income_slope"] * rel)
        passing = rng.normal(0.0, 1.0, n) * own_sd / np.sqrt(2.0)
        rho = p["economy.spell_persistence"]
        spell_sd = p["economy.spell_sd"] * np.exp(p["economy.spell_income_slope"] * rel)
        spell = rho * st["growth_spell"] + rng.normal(0.0, 1.0, n) * spell_sd * np.sqrt(1 - rho ** 2)
        noise = spell + passing - st["passing_noise"]

        damage = st["climate_damage"]
        at_war = (st["civil_war"] > 0) | (st["interstate_wars"] > 0)
        g = (model + resid + (democracy - held)
             + (shift - st["income_shift_applied"]) + st["channel:growth"]
             - p["economy.war_cost"] * at_war
             - st["fiscal_crisis_hit"] - st["war_damage"]
             - (damage - st["climate_damage_applied"])
             + world + noise)
        g = np.clip(g, -0.5, 0.3)
        st["gdp_pc"] = np.maximum(y * np.exp(g), 150.0)
        st["income_2011"] = st["gdp_pc"] / p["economy.income_unit_ratio"]
        st["gdp_pc_growth"] = g
        st["democracy_income"] = democracy
        st["gdp_pc_growth_recent"] = st["gdp_pc_growth_recent"] + (g - st["gdp_pc_growth_recent"]) / 5.0
        st["growth_residual"] = resid * 0.5 ** (1.0 / p["economy.residual_half_life"])
        st["income_shift_applied"] = shift
        st["climate_damage_applied"] = np.full(n, float(damage))
        st["world_growth_shock"] = world
        st["growth_spell"], st["passing_noise"] = spell, passing
        st["frontier_income"] = frontier * np.exp(g_f + world)
