"""Energy, emissions and climate v0.

Emissions per person = income per person x carbon intensity of income.
Carbon intensity falls each year at a pace read from history (1990-2022), which
already includes the energy transition so far; policies speed it up or slow it.

Warming follows cumulative CO2 through the transient climate response to
cumulative emissions (TCRE) assessed by the IPCC (AR6 WG1, 2021): 0.45 C per
1,000 Gt CO2, likely range 0.27-0.63. Other greenhouse gases and aerosols add a
contested share on top. FaIR replaces this in the next version.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import Estimate, Report, cluster_bootstrap, joint, panel, world


def run():
    p = panel()
    p = p[(p.population > 500_000) & (p.year >= 1990) & (p.year <= 2022)].sort_values(["code", "year"]).copy()
    p["ci"] = p.co2_mt * 1e6 / (p.gdp_pc * p.population)  # tonnes CO2 per international dollar
    p["dlnci"] = p.groupby("code").ci.transform(lambda s: np.log(s).diff())
    p["lny"] = np.log(p.gdp_pc)
    d = p.dropna(subset=["dlnci", "lny"])
    d = d[d.dlnci.abs() < 0.3]

    def fit(s):
        X = np.column_stack([np.ones(len(s)), s.lny - 9.5, (s.year - 2010) / 10])
        b, *_ = np.linalg.lstsq(X, s.dlnci.to_numpy(), rcond=None)
        return b

    b = fit(d)
    draws = cluster_bootstrap(d, fit, n=300, seed=5)
    recent = d[d.year >= 2012]
    w_recent = np.average(recent.dlnci, weights=recent.co2_mt)

    w = world().set_index("year")
    cum_2024 = float(w.at[2024, "cumulative_co2"]) / 1000  # Gt CO2
    cum_2025 = float(w.at[2025, "cumulative_co2"]) / 1000
    rep = Report("Energy, emissions and climate")
    rep.add(f"Yearly change in the carbon intensity of income, {len(d)} country-years 1991-2022:",
            f"- {b[0]:+.4f} per year at income of about 13,000 dollars, {b[1]:+.4f} for each log point "
            f"richer, {b[2]:+.4f} per decade later (positive: once income is held fixed, the decline has slowed). "
            "The engine leaves this time trend out, because extrapolating it a century ahead would dominate everything else.",
            f"- Since 2012, weighted by emissions: {w_recent:+.4f} per year.",
            f"- Unexplained yearly spread: {np.std(d.dlnci - np.column_stack([np.ones(len(d)), d.lny - 9.5, (d.year - 2010) / 10]) @ b):.3f}.",
            "",
            f"Cumulative CO2 emitted since 1750 by 2024: {cum_2024:,.0f} Gt (Global Carbon Budget via Our World in Data).",
            "Warming from future CO2 uses the IPCC AR6 TCRE (0.45 C per 1,000 Gt CO2, likely 0.27-0.63). "
            "Warming in 2025 starts at 1.35 C above 1850-1900 (range 1.25-1.45), from the WMO and Copernicus "
            "assessments of recent years, cited from general knowledge.")
    ev = "This panel: Global Carbon Budget emissions and Maddison income via Our World in Data, 1990-2022"
    est = [
        Estimate.from_draws("energy.intensity_trend", "log change per year", b[0], draws[:, 0], "moderate", ev,
                            "Yearly change in carbon intensity of income at about 13,000 dollars"),
        Estimate.from_draws("energy.intensity_income", "log change per year per log point of income", b[1],
                            draws[:, 1], "moderate", ev, "How the pace changes with income"),
        Estimate.from_draws("energy.intensity_acceleration", "log change per year per decade", b[2], draws[:, 2],
                            "contested", ev, "Whether the transition keeps speeding up"),
        Estimate("climate.tcre", "C per 1,000 Gt CO2", 0.45, 0.27, 0.63, "strong",
                 "IPCC AR6 WG1 (2021), Summary for Policymakers D.1.1", "Warming per cumulative CO2"),
        Estimate("climate.non_co2_share", "share added to CO2 warming", 0.15, 0.0, 0.3, "contested",
                 "IPCC AR6 WG1 scenario assessments; depends on methane and aerosol paths",
                 "Extra warming from other gases and aerosols, as a share of CO2 warming"),
        Estimate("climate.start_warming", "C above 1850-1900", 1.35, 1.25, 1.45, "moderate",
                 "WMO and Copernicus assessments of 2023-2025 (general knowledge)", "Warming in 2025"),
        Estimate("climate.damage_quadratic", "share of income lost per C squared", 0.004, 0.0018, 0.0074, "contested",
                 "Range from the DICE damage function (Nordhaus) to the Howard and Sterner (2017) meta-analysis "
                 "(general knowledge)", "Income lost to warming: this coefficient times warming squared"),
    ]
    tables = {"cumulative_co2_2024_gt": cum_2024, "cumulative_co2_2025_gt": cum_2025,
              "intensity_noise_sd": float(np.std(d.dlnci - np.column_stack([np.ones(len(d)), d.lny - 9.5, (d.year - 2010) / 10]) @ b)),
              "joint": {"energy.intensity": joint(["energy.intensity_trend", "energy.intensity_income",
                                                   "energy.intensity_acceleration"], draws)}}
    return est, rep, tables


if __name__ == "__main__":
    e, r, t = run()
    print(r.markdown())
