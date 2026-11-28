"""Energy, emissions and climate, version 0.

Emissions per person = income x carbon intensity of income. Intensity falls at
the pace estimated for 1991-2022 at the country's income level (faster in richer
countries), held at its 2025 value rather than extrapolating the trend in the
pace; policies move it through the emissions channel. Yearly noise is passing,
not cumulative.

Warming follows cumulative CO2 (IPCC AR6 TCRE), with a contested share added for
other gases and aerosols, and land-use emissions held at today's level. FaIR, a
full simple climate model, replaces this in the next version. Damages are a
quadratic share of income, with a contested coefficient spanning DICE to
meta-analyses.
"""
from __future__ import annotations

import numpy as np

from ..module import Module, Slot
from ..params import Grade
from ..science import Science
from .common import design


class Energy(Module):
    name = "energy"
    slot = Slot.ENERGY_EMISSIONS
    reads = frozenset({"gdp_pc", "income_2011", "population", "channel:emissions"})
    writes = frozenset({"co2_pc", "carbon_intensity_path", "world_co2"})

    def __init__(self, science: Science):
        self.noise_sd = float(science.tables["climate"]["intensity_noise_sd"]) / np.sqrt(2.0)
        self.parameters = tuple(science.prefixed("energy."))

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        y_m = st["income_2011"]
        pace = (p["energy.intensity_trend"] + p["energy.intensity_acceleration"] * 1.5
                + p["energy.intensity_income"] * (np.log(y_m) - 9.5))
        path = st["carbon_intensity_path"] * np.exp(np.clip(pace, -0.12, 0.05))
        noise = rng.normal(0.0, self.noise_sd, len(path))
        co2 = path * np.exp(st["channel:emissions"] + noise) * st["gdp_pc"]
        st["carbon_intensity_path"] = path
        st["co2_pc"] = co2
        st["world_co2"] = float(np.sum(co2 * st["population"]) / 1e9)


class Climate(Module):
    name = "climate"
    slot = Slot.CLIMATE
    reads = frozenset({"world_co2"})
    writes = frozenset({"cumulative_co2", "warming", "climate_damage"})
    event_types = frozenset({"threshold"})

    def __init__(self, science: Science):
        self.start_cumulative = float(science.tables["climate"]["cumulative_co2_2025_gt"])
        self.parameters = (*science.prefixed("climate."),
                           design("climate.land_use_gt", "Gt CO2 per year", 2.5, 4.0, 5.5,
                                  "Net land-use emissions about 4 Gt a year (Global Carbon Budget 2024, general "
                                  "knowledge); held at today's level until the land module.",
                                  "CO2 from land use each year", grade=Grade.MODERATE))

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        before = float(st["warming"])
        cum = float(st["cumulative_co2"]) + float(st["world_co2"]) + p["climate.land_use_gt"]
        warming = p["climate.start_warming"] + p["climate.tcre"] / 1000.0 * (cum - self.start_cumulative) * (
            1.0 + p["climate.non_co2_share"])
        st["cumulative_co2"] = cum
        st["warming"] = warming
        st["climate_damage"] = p["climate.damage_quadratic"] * (warming ** 2 - p["climate.start_warming"] ** 2)
        for line in (1.5, 2.0, 2.5, 3.0, 4.0):
            if before < line <= warming:
                ctx.emit("threshold", magnitude=warming, data={"kind": "warming", "line": line})
