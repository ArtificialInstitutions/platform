"""Demography v0: fertility, life expectancy and population growth.

Until age structures (UN World Population Prospects) are in the data, population
is modelled without ages:
- Fertility falls at a speed that blends two things read from history
  1960-2019: the typical pace at its level (the 'hump': slow at very high and at
  low fertility, fastest around 4-5 children) and the country's own recent trend,
  which captures stalls and fast transitions. Below 2 children the future is contested: the UN assumes a slow
  recovery towards about 1.75, while recent history shows continued decline. The engine
  treats the long-run level as contested and lets fertility drift towards it.
- Life expectancy gains depend on its level (the pattern behind the UN's
  projections): about 0.4 years per year at 50-65, about 0.2 above 75.
- Population growth follows fertility now and 25 years ago (population momentum)
  and life expectancy, fitted on 1985-2019.
Validated by simulating 2000-2020 from 2000 with the model's own fertility and
life expectancy, and comparing with what happened.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import Estimate, Report, cluster_bootstrap, joint, panel

FERT_EDGES = np.arange(1.0, 8.01, 0.5)
LE_EDGES = np.arange(40.0, 90.01, 5.0)
LAG = 25


def prepared() -> pd.DataFrame:
    p = panel()
    p = p[p.population > 500_000].sort_values(["code", "year"]).copy()
    g = p.groupby("code")
    p["dfert"] = g.fertility.diff()
    p["dle"] = g.life_expectancy.diff()
    p["r"] = g.population.transform(lambda s: np.log(s).diff())
    p["fert_lag"] = g.fertility.shift(LAG)
    p["fert_trend"] = g.fertility.transform(lambda x: (x.shift(1) - x.shift(6)) / 5)  # last five years, per year
    return p


def curve(q: pd.DataFrame, x: str, dx: str, edges: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    b = pd.cut(q[x], edges)
    s = q.groupby(b, observed=False)[dx]
    return s.mean().to_numpy(), s.std().to_numpy()


def pop_design(d: pd.DataFrame) -> np.ndarray:
    return np.column_stack([np.ones(len(d)), d.fertility, d.fert_lag, np.log(d.life_expectancy)])


def fit_growth(d: pd.DataFrame) -> np.ndarray:
    beta, *_ = np.linalg.lstsq(pop_design(d), d.r.to_numpy(), rcond=None)
    return beta


def fertility_weights(q: pd.DataFrame, fert_curve: np.ndarray) -> np.ndarray:
    q = q.dropna(subset=["dfert", "fert_trend", "fertility"])
    typical = fert_curve[np.clip(np.digitize(q.fertility, FERT_EDGES) - 1, 0, len(fert_curve) - 1)]
    w, *_ = np.linalg.lstsq(np.column_stack([typical, q.fert_trend]), q.dfert.to_numpy(), rcond=None)
    return w


def simulate(start: pd.DataFrame, hist: pd.DataFrame, beta, fert_curve, le_curve, years: int,
             weights=(1.0, 0.0)) -> pd.DataFrame:
    """Run fertility, life expectancy and population forward from `start`, using the model only."""
    s = start.set_index("code")
    pop, fert, le = s.population.copy(), s.fertility.copy(), s.life_expectancy.copy()
    trend = s.fert_trend.fillna(0.0).copy()
    lagged = hist.set_index(["code", "year"]).fertility
    y0 = int(start.year.iloc[0])
    for k in range(years):
        y = y0 + k + 1
        fi = np.clip(np.digitize(fert, FERT_EDGES) - 1, 0, len(fert_curve) - 1)
        change = weights[0] * fert_curve[fi] + weights[1] * trend
        fert = np.maximum(fert + change, 1.0)
        trend = trend + (change - trend) / 5
        li = np.clip(np.digitize(le, LE_EDGES) - 1, 0, len(le_curve) - 1)
        le = le + le_curve[li]
        fl = np.array([lagged.get((c, y - LAG), np.nan) for c in s.index])
        r = beta[0] + beta[1] * fert + beta[2] * fl + beta[3] * np.log(le)
        pop = pop * np.exp(np.nan_to_num(r))
    return pd.DataFrame({"population": pop, "fertility": fert, "life_expectancy": le})


def run():
    p = prepared()
    q = p[(p.year >= 1961) & (p.year <= 2019)]
    fert_mean, fert_sd = curve(q, "fertility", "dfert", FERT_EDGES)
    fert_mean = np.nan_to_num(fert_mean)
    w = fertility_weights(q, fert_mean)
    le_q = q[q.dle.abs() < 5]  # leave out wars and famines; they enter as shocks
    le_mean, le_sd = curve(le_q, "life_expectancy", "dle", LE_EDGES)
    d = p[(p.year >= 1985) & (p.year <= 2019)].dropna(subset=["r", "fertility", "fert_lag", "life_expectancy"])
    d = d[d.r.abs() < 0.08]
    beta = fit_growth(d)
    draws = cluster_bootstrap(d, fit_growth, n=300, seed=4)

    # validation: fit curves and growth on data before 2000, simulate 2000-2020
    qa = p[(p.year >= 1961) & (p.year <= 1999)]
    fm, _ = curve(qa, "fertility", "dfert", FERT_EDGES)
    lm, _ = curve(qa[qa.dle.abs() < 5], "life_expectancy", "dle", LE_EDGES)
    fm, lm = np.nan_to_num(fm), np.nan_to_num(lm)
    wa = fertility_weights(qa, fm)
    da = d[d.year < 2000]
    ba = fit_growth(da)
    start = p[(p.year == 2000)].dropna(subset=["population", "fertility", "life_expectancy"])
    sim = simulate(start, p, ba, fm, lm, 20, wa)
    actual = p[p.year == 2020].set_index("code").reindex(sim.index)
    ok = actual.population.notna()
    err_pop = np.abs(np.log(sim.population[ok] / actual.population[ok]))
    world_err = sim.population[ok].sum() / actual.population[ok].sum() - 1
    err_f = (sim.fertility - actual.fertility).abs()
    err_le = (sim.life_expectancy - actual.life_expectancy).abs()

    rep = Report("Demography: fertility, life expectancy, population")
    rep.add("Yearly change of fertility by level, 1961-2019 (children per woman per year):", "",
            "| Fertility | " + " | ".join(f"{a:.1f}-{b:.1f}" for a, b in zip(FERT_EDGES[:-1], FERT_EDGES[1:])) + " |",
            "|" + " --- |" * len(FERT_EDGES),
            "| Change | " + " | ".join(f"{m:+.3f}" for m in fert_mean) + " |", "",
            f"Each year's change = {w[0]:.2f} x the typical change at that level + {w[1]:.2f} x the country's "
            "own trend over the last five years.", "",
            "Yearly gain in life expectancy by level, 1961-2019 (years per year):", "",
            "| Life expectancy | " + " | ".join(f"{a:.0f}-{b:.0f}" for a, b in zip(LE_EDGES[:-1], LE_EDGES[1:])) + " |",
            "|" + " --- |" * len(LE_EDGES),
            "| Gain | " + " | ".join(f"{m:+.2f}" for m in le_mean) + " |", "",
            f"Population growth = {beta[0]:.3f} + {beta[1]:.4f} x fertility + {beta[2]:.4f} x fertility {LAG} years ago "
            f"+ {beta[3]:.4f} x ln(life expectancy), fitted on {len(d)} country-years 1985-2019.", "",
            "**Out of sample** (fitted before 2000, simulated 2000-2020 from 2000 with the model's own fertility and "
            "life expectancy):",
            f"- World population of the {int(ok.sum())} countries: {world_err:+.1%} after 20 years.",
            f"- Typical country error (median): {np.median(err_pop):.1%} in population, "
            f"{np.median(err_f):.2f} children per woman, {np.median(err_le):.1f} years of life expectancy.",
            f"- 90th percentile country error in population: {np.percentile(err_pop, 90):.1%}.", "",
            "Without age structure and migration this is a stand-in for the cohort model; it is replaced "
            "when UN WPP age data are added.")

    ev = "This panel: V-Dem v16 external variables (fertility, life expectancy) and population, 1961-2019"
    names = ["demography.growth_const", "demography.growth_fertility", "demography.growth_fertility_lag",
             "demography.growth_ln_life_expectancy"]
    est = [Estimate.from_draws(n, "per year", float(b), draws[:, i], "moderate", ev,
                               "Population growth equation") for i, (n, b) in enumerate(zip(names, beta))]
    low = p[(p.year >= 2015) & (p.year <= 2024) & (p.fertility < 1.5)]
    est.append(Estimate("demography.low_fertility_target", "children per woman", 1.45, 1.0, 1.85,
                        "contested", "UN WPP 2024 assumes slow recovery towards about 1.75; recent history shows "
                                     f"continued decline ({low.code.nunique()} countries below 1.5 in 2015-2024, "
                                     "this panel). Range spans both.",
                        "Level that fertility below replacement (2.1) drifts towards over the following decades"))
    tables = {"fertility_edges": FERT_EDGES.tolist(), "fertility_change": np.nan_to_num(fert_mean).round(4).tolist(),
              "fertility_change_sd": np.nan_to_num(fert_sd).round(4).tolist(),
              "fertility_weights": w.round(4).tolist(),
              "life_expectancy_edges": LE_EDGES.tolist(), "life_expectancy_gain": np.nan_to_num(le_mean).round(4).tolist(),
              "life_expectancy_gain_sd": np.nan_to_num(le_sd).round(4).tolist(), "fertility_lag_years": LAG,
              "joint": {"demography.growth": joint(names, draws)}}
    return est, rep, tables


if __name__ == "__main__":
    e, r, t = run()
    print(r.markdown())
