"""Public finance: how governments respond to their own debt.

Fiscal reaction function (Bohn 1998; Mendoza and Ostry 2008; Ghosh et al. 2013):
the primary balance (revenue minus spending before interest, % of GDP) as a
function of last year's balance and debt, within countries:

    balance_t = country effect + persistence * balance_{t-1} + response * debt_{t-1} + cycle * growth_t

A positive response means governments tighten as debt rises, which keeps debt
from exploding. Estimated on IMF World Economic Outlook actuals 1990-2025
(October 2026 database); ranges from resampling countries.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import SCIENCE, Estimate, Report, joint


def load() -> pd.DataFrame:
    w = pd.read_csv(SCIENCE / "data" / "imf_weo.csv")
    w = w[(~w.projection) & (w.year >= 1990)].sort_values(["code", "year"]).copy()
    g = w.groupby("code")
    w["pb_prev"] = g.primary_balance.shift(1)
    w["debt_prev"] = g.debt.shift(1)
    w = w.dropna(subset=["primary_balance", "pb_prev", "debt_prev", "growth"])
    w = w[(w.debt_prev < 300) & (w.primary_balance.abs() < 30) & (w.growth.abs() < 30)]
    n = w.groupby("code").year.count()
    return w[w.code.isin(n[n >= 15].index)]


def fit(d: pd.DataFrame) -> np.ndarray:
    cols = ["primary_balance", "pb_prev", "debt_prev", "growth"]
    dm = d[cols] - d.groupby("code")[cols].transform("mean")  # within countries
    X = dm[["pb_prev", "debt_prev", "growth"]].to_numpy()
    b, *_ = np.linalg.lstsq(X, dm.primary_balance.to_numpy(), rcond=None)
    return b


def run():
    d = load()
    b = fit(d)
    rng = np.random.default_rng(8)
    codes = d.code.unique()
    by = {c: g for c, g in d.groupby("code")}
    draws = []
    for _ in range(300):
        pick = rng.choice(codes, len(codes))
        s = pd.concat([by[c].assign(code=f"{c}#{k}") for k, c in enumerate(pick)])
        draws.append(fit(s))
    draws = np.array(draws)
    long_run = b[1] / (1 - b[0])
    rep = Report("Public finance: how governments respond to debt")
    rep.add(f"Fiscal reaction, {len(d)} country-years in {d.code.nunique()} countries, IMF WEO actuals 1990-2025, "
            "within countries:",
            f"- Persistence of the primary balance: {b[0]:.3f} "
            f"({np.percentile(draws[:, 0], 2.5):.3f} to {np.percentile(draws[:, 0], 97.5):.3f}).",
            f"- Response to last year's debt: {b[1]:.4f} points of GDP per point of debt "
            f"({np.percentile(draws[:, 1], 2.5):.4f} to {np.percentile(draws[:, 1], 97.5):.4f}); "
            f"in the long run {long_run:.3f}.",
            f"- Response to growth: {b[2]:.3f} points of GDP per point of growth.",
            "A positive response to debt is Bohn's (1998) test of sustainable public finance. The engine applies it "
            "to the part of fiscal policy that AI governments do not set.")
    ev = "IMF World Economic Outlook database, October 2026; fiscal reaction function after Bohn (1998)"
    names = ["public_finance.balance_persistence", "public_finance.debt_response", "public_finance.growth_response"]
    units = ["share kept each year", "% of GDP per % of GDP of debt", "% of GDP per % growth"]
    desc = ["How much of last year's primary balance carries over", "How governments tighten as debt rises",
            "How the primary balance moves with the economy"]
    est = [Estimate.from_draws(n, u, float(v), draws[:, k], "moderate", ev, t)
           for k, (n, u, v, t) in enumerate(zip(names, units, b, desc))]
    rep.add("Country fixed effects are not carried into the engine: kept for a century they reproduce each "
            "country's 1990-2025 deficit habit and debt explodes. The engine instead moves each country's primary "
            "balance toward the balance that holds its 2025 debt steady, plus this response to debt above 2025.")
    return est, rep, {"joint": {"public_finance.reaction": joint(names, draws)}}


if __name__ == "__main__":
    e, r, _ = run()
    print(r.markdown())
