"""Wellbeing and distribution v0.

Life satisfaction (World Happiness Report, Cantril ladder 0-10) across countries
today, explained by income, health and freedom: a reduced form of the six-factor
model the World Happiness Report itself uses (which also includes social support,
generosity and corruption). Corruption is left out: in this cross-section its
coefficient came out positive, the opposite of the report's own table, and held at
zero it left the other terms fitted for a term that was not there (decision 131 and
the research session's check of 2 December 2026).

Extreme poverty from income and inequality: incomes are taken as lognormal with
the country's Gini; the share below $3.00 a day follows once survey income is
linked to national income. That link (survey mean as a share of GDP per person)
is fitted to the World Bank's poverty figures.
"""
from __future__ import annotations

import json

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm

from common import SCIENCE, Estimate, Report, joint

PROTOTYPE = SCIENCE.parent / "prototype"


def load():
    cs = json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]
    return [c for c in cs if c["pop"] > 500_000]


def poverty_share(gdp_pc, gini, link, line=3.0):
    sigma = np.sqrt(2) * norm.ppf((np.asarray(gini) + 1) / 2)  # Gini on a 0-1 scale
    mean_daily = link * np.asarray(gdp_pc) / 365
    mu = np.log(mean_daily) - sigma ** 2 / 2
    return norm.cdf((np.log(line) - mu) / sigma)


def run():
    cs = load()
    rng = np.random.default_rng(6)
    # life satisfaction, from countries whose values are measured (not estimated)
    # the same countries as when corruption was a term, so that only the equation changed
    sat = [c for c in cs if not {"hap", "gdp", "le", "civ", "cor"} & set(c["est"])]
    y = np.array([c["hap"] for c in sat])
    X = np.column_stack([np.ones(len(sat)), [np.log(c["gdp"]) - 9.5 for c in sat], [c["le"] - 72 for c in sat],
                         [c["civ"] for c in sat]])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r2 = 1 - np.sum((y - X @ b) ** 2) / np.sum((y - y.mean()) ** 2)
    draws = []
    for _ in range(500):
        i = rng.integers(0, len(y), len(y))
        draws.append(np.linalg.lstsq(X[i], y[i], rcond=None)[0])
    draws = np.array(draws)
    # cross-validated error, 10 folds
    folds = rng.permutation(len(y)) % 10
    cv = np.zeros(len(y))
    for k in range(10):
        bk, *_ = np.linalg.lstsq(X[folds != k], y[folds != k], rcond=None)
        cv[folds == k] = X[folds == k] @ bk
    rmse_cv, rmse_mean = np.sqrt(np.mean((cv - y) ** 2)), np.std(y)

    # poverty link
    pov = [c for c in cs if not {"pov", "gini", "gdp"} & set(c["est"])]
    g, gi, pv = (np.array([c[k] for c in pov]) for k in ("gdp", "gini", "pov"))
    loss = lambda link: np.mean((np.log1p(100 * poverty_share(g, gi, link)) - np.log1p(100 * pv)) ** 2)
    link = minimize_scalar(loss, bounds=(0.1, 1.5), method="bounded").x
    pred = poverty_share(g, gi, link)
    mae = np.mean(np.abs(pred - pv)) * 100
    boots = []
    for _ in range(300):
        i = rng.integers(0, len(g), len(g))
        l2 = lambda link: np.mean((np.log1p(100 * poverty_share(g[i], gi[i], link)) - np.log1p(100 * pv[i])) ** 2)
        boots.append(minimize_scalar(l2, bounds=(0.1, 1.5), method="bounded").x)

    rep = Report("Wellbeing and poverty")
    names = ["constant (income 13,000, life expectancy 72)", "log income", "life expectancy (years)",
             "civil liberties (0-1)"]
    rep.add(f"Life satisfaction across {len(y)} countries with measured values (R squared {r2:.2f}):", "",
            "| Term | Coefficient | 95% range |", "| --- | --- | --- |")
    for j, n in enumerate(names):
        lo, hi = np.percentile(draws[:, j], [2.5, 97.5])
        rep.add(f"| {n} | {b[j]:.3f} | {lo:.3f} to {hi:.3f} |")
    rep.add("", f"Cross-validated error: {rmse_cv:.2f} points on the 0-10 ladder, against {rmse_mean:.2f} "
                "for guessing the average. Coefficients describe differences between countries, not proven causes.", "",
            f"Poverty: survey income is {link:.2f} of GDP per person on average (95% range "
            f"{np.percentile(boots, 2.5):.2f} to {np.percentile(boots, 97.5):.2f}); with it, the lognormal model "
            f"misses the World Bank's extreme-poverty share by {mae:.1f} points on average across {len(g)} countries.")
    ev_s = "World Happiness Report, World Bank, UN WPP, V-Dem: latest year, measured values only"
    keys = ["const", "log_income", "life_expectancy", "civil_liberties"]
    est = [Estimate.from_draws(f"wellbeing.satisfaction_{k}", "ladder points per unit", b[j], draws[:, j], "moderate",
                               ev_s, f"Life satisfaction equation: {names[j]}") for j, k in enumerate(keys)]
    est.append(Estimate.from_draws("distribution.survey_link", "share of GDP per person", link, np.array(boots),
                                   "moderate", "World Bank Poverty and Inequality Platform; lognormal incomes",
                                   "Survey income as a share of GDP per person"))
    return est, rep, {"joint": {"wellbeing.satisfaction": joint([f"wellbeing.satisfaction_{k}" for k in keys], draws)}}


if __name__ == "__main__":
    e, r, _ = run()
    print(r.markdown())
