"""Economy v0: conditional convergence in income per person.

Model (5-year periods, 1960-2020, countries above 500,000 people):
    growth_it = a + b*ln(income) + c1*ln(life expectancy) + c2*fertility
                + c3*rule_of_law + c4*polyarchy + c5*physical_integrity + period_t + e_it

The period effects are worldwide shocks (oil crises, debt crises, 2008, COVID).
The engine uses the average of recent periods as the baseline and draws world
shocks from their spread.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from common import Estimate, Report, cluster_bootstrap, joint, panel

PANEL_VARS = ["fertility", "rule_of_law", "polyarchy", "physical_integrity"]
X = ["lny", "lnle", *PANEL_VARS, "g_prev"]
PERIOD = 5


def periods(p: pd.DataFrame) -> pd.DataFrame:
    p = p[p.population > 500_000]
    rows = []
    for code, g in p.groupby("code"):
        g = g.set_index("year")
        for t in range(1960, 2016, PERIOD):
            if t in g.index and t + PERIOD in g.index:
                y0, y1 = g.at[t, "gdp_pc"], g.at[t + PERIOD, "gdp_pc"]
                if pd.notna(y0) and pd.notna(y1) and y0 > 0 and y1 > 0:
                    r = {"code": code, "t": t, "g": np.log(y1 / y0) / PERIOD, "lny": np.log(y0),
                         "lnle": np.log(g.at[t, "life_expectancy"]) if pd.notna(g.at[t, "life_expectancy"]) else np.nan}
                    for c in PANEL_VARS:
                        r[c] = g.at[t, c]
                    r["g_prev"] = (np.log(y0 / g.at[t - PERIOD, "gdp_pc"]) / PERIOD
                                   if t - PERIOD in g.index and pd.notna(g.at[t - PERIOD, "gdp_pc"]) else np.nan)
                    rows.append(r)
    return pd.DataFrame(rows).dropna(subset=["g", *X])


def design(d: pd.DataFrame, ts: list[int]) -> np.ndarray:
    cols = [np.ones(len(d))] + [d[c].to_numpy() for c in X] + [(d.t == t).to_numpy(float) for t in ts[1:]]
    return np.column_stack(cols)


def fit(d: pd.DataFrame) -> np.ndarray:
    ts = sorted(d.t.unique())
    beta, *_ = np.linalg.lstsq(design(d, ts), d.g.to_numpy(), rcond=None)
    return beta


def unpack(beta: np.ndarray, ts: list[int]):
    k = 1 + len(X)
    coefs = dict(zip(X, beta[1:k]))
    period = np.concatenate([[0.0], beta[k:]]) + beta[0]  # period-specific intercepts
    return coefs, dict(zip(ts, period))


def run(report_only=False):
    p = panel()
    d = periods(p).dropna(subset=["g_prev"])
    ts = sorted(d.t.unique())
    beta = fit(d)
    coefs, period = unpack(beta, ts)
    resid = d.g.to_numpy() - design(d, ts) @ beta
    draws = cluster_bootstrap(d, lambda s: fit(s)[1:1 + len(X)], n=300, seed=1)

    # out-of-sample: fit on periods starting up to 1995, predict 2000-2015
    train, test = d[d.t <= 1995], d[d.t >= 2000]
    b_tr = fit(train)
    c_tr, per_tr = unpack(b_tr, sorted(train.t.unique()))
    base_tr = np.mean([per_tr[t] for t in sorted(per_tr)[-4:]])
    pred = base_tr + sum(c_tr[c] * test[c] for c in X)
    pred_naive = np.full(len(test), train.g.mean())
    persist = test.g_prev
    rmse = lambda a, b: float(np.sqrt(np.nanmean((np.asarray(a) - np.asarray(b)) ** 2)))
    # world shocks cancel out of cross-country comparisons, so also score ranking within each period
    rank = np.mean([spearmanr(pred[test.t == t], test.g[test.t == t]).statistic for t in sorted(test.t.unique())])
    rank_p = np.mean([spearmanr(persist[test.t == t], test.g[test.t == t], nan_policy="omit").statistic
                      for t in sorted(test.t.unique())])

    # world income per person from countries with data in every year 1960-2019 (a balanced panel)
    full = p[(p.year >= 1960) & (p.year <= 2019)].dropna(subset=["gdp_pc", "population"])
    keep = full.groupby("code").year.count() == 60
    full = full[full.code.isin(keep[keep].index)]
    tot = full.assign(gdp=full.gdp_pc * full.population).groupby("year")[["gdp", "population"]].sum()
    world_annual_sd = float(np.log(tot.gdp / tot.population).diff().std())
    world_countries = int(keep.sum())
    recent = [period[t] for t in ts if 1995 <= t <= 2010]
    base = float(np.mean(recent))
    shocks = np.array([period[t] for t in ts]) - np.mean([period[t] for t in ts])
    # yearly noise: how much a year's growth departs from its country's five-year average
    a = p[p.population > 500_000].sort_values(["code", "year"]).copy()
    a["ga"] = a.groupby("code").gdp_pc.transform(lambda s: np.log(s).diff())
    a["dev"] = a.ga - a.groupby(["code", a.year // PERIOD]).ga.transform("mean")
    annual_sd = float(a.dev.std())

    # luck is smaller in richer economies: spread as a function of income, sd(lny) = sd_ref * exp(slope * (lny - 9.5)),
    # from a regression of log absolute deviations on log income (E[log|z|] = -0.635 for a normal variable)
    def scaled(x, lny):
        ok = (np.abs(x) > 1e-6) & np.isfinite(lny)
        b, c = np.polyfit(lny[ok] - 9.5, np.log(np.abs(x[ok])), 1)
        return float(np.exp(c + 0.635)), float(b)
    noise_ref, noise_slope = scaled(a.dev.to_numpy(), np.log(a.gdp_pc.to_numpy()) if "gdp_pc" in a else a.lny.to_numpy())
    spell_ref, spell_slope = scaled(resid, d.lny.to_numpy())
    demean = lambda x: np.asarray(x) - pd.Series(np.asarray(x), index=test.index).groupby(test.t).transform("mean").to_numpy()

    lam = -np.log(1 + PERIOD * coefs["lny"]) / PERIOD
    rep = Report("Economy: conditional convergence")
    rep.add(f"{len(d)} country-periods, {d.code.nunique()} countries, periods starting 1960 to 2015.", "",
            "| Coefficient | Estimate | 95% range (country bootstrap) |", "| --- | --- | --- |")
    for i, c in enumerate(X):
        lo, hi = np.percentile(draws[:, i], [2.5, 97.5])
        rep.add(f"| {c} | {coefs[c]:.4f} | {lo:.4f} to {hi:.4f} |")
    rep.add("", f"Convergence speed: {lam * 100:.1f}% of the income gap closes per year, other things equal "
                f"(the literature's 'iron law' is about 2%).",
            f"Baseline growth term (average of periods 1995-2010): {base:.4f}. "
            f"Spread of world shocks between periods: {np.std(shocks):.4f} per year.",
            f"Country noise: {annual_sd:.4f} per year around five-year averages (passing); five-year growth the model "
            f"does not explain: {np.std(resid):.4f} per year (spells). World income per person varies by "
            f"{world_annual_sd:.4f} a year.", "",
            "**Out of sample** (fitted on 1960-1995, tested on 2000-2020):", "",
            f"- Error of the growth forecast: {rmse(pred, test.g):.4f} per year, against {rmse(pred_naive, test.g):.4f} "
            f"for the average-growth guess and {rmse(persist, test.g):.4f} for 'same as the last five years'.",
            f"- With worldwide shocks removed (they cannot be known in advance): {rmse(demean(pred), demean(test.g)):.4f} "
            f"for the model, {rmse(0, demean(test.g)):.4f} for 'every country grows at the world rate' and "
            f"{rmse(demean(persist), demean(test.g)):.4f} for 'same as before'.",
            f"- Ranking countries within each period (Spearman): {rank:.2f} for the model, {rank_p:.2f} for 'same as before'.",
            "",
            "Polyarchy enters negatively once rule of law is held fixed. Across countries without fixed effects, "
            "this mixes many things; with country fixed effects, Acemoglu et al. (2019) find democratisation raises "
            "income by about 20% over 25 years. The engine therefore treats this effect as contested, with a range "
            "spanning both results.")

    ev = "This panel: Maddison Project income and V-Dem v16, 1960-2020; see science/reports/validation.md"
    est = []
    names = {"lny": ("economy.convergence", "per year per log point of income"),
             "lnle": ("economy.health_effect", "per year per log point of life expectancy"),
             "fertility": ("economy.fertility_effect", "per year per child per woman"),
             "rule_of_law": ("economy.rule_of_law_effect", "per year per index point"),
             "physical_integrity": ("economy.physical_integrity_effect", "per year per index point"),
             "g_prev": ("economy.momentum", "share of the previous five years' growth carried forward")}
    for i, c in enumerate(X):
        if c in names:
            n, unit = names[c]
            est.append(Estimate.from_draws(n, unit, coefs[c], draws[:, i], "moderate", ev,
                                           f"Effect on yearly growth of income per person ({c})"))
    i = X.index("polyarchy")
    # Democracy and income. Acemoglu, Naidu, Restrepo and Robinson find income 21.24% higher in the long run
    # after a democratisation (Table 2, column 3; read by the research session, docs/research/
    # sensitivity-2026-12.md, item 7). A democratisation is about half a point of the index, so the high end is
    # ln(1.2124) / 0.5 per index point. This pooled panel gives the opposite sign, and re-estimates that let
    # countries differ find about half the paper's size. The range is therefore the paper's size on both sides
    # of zero. Before 2 December 2026 the engine took the paper's yearly push and let it fade at its own slower
    # pace, which gave 88% in the long run.
    long_run = float(np.log(1.2124) / 0.5)
    est.append(Estimate("economy.democracy_level", "log points of income in the long run per index point", 0.0,
                        -long_run, long_run, "contested",
                        ev + "; Acemoglu, Naidu, Restrepo and Robinson (2019), JPE 127(1)",
                        "Long-run effect of electoral democracy on income: negative in this pooled panel "
                        f"(growth coefficient {coefs['polyarchy']:+.3f} per index point), positive with country "
                        "fixed effects in Acemoglu et al. (21% for a democratisation)."))
    est.append(Estimate("economy.baseline", "per year", base, base - 0.01, base + 0.01, "contested", ev,
                        "Growth term shared by all countries: the pace of the world technology frontier. "
                        "Its future is uncertain; the range is plus or minus 1 point a year."))
    est.append(Estimate("economy.world_shock_sd", "per year", world_annual_sd, world_annual_sd * 0.7,
                        world_annual_sd * 1.3, "moderate", f"World income per person over the {world_countries} countries with Maddison data every year 1960-2019",
                        "Spread of worldwide yearly growth shocks (world income per person)"))
    est.append(Estimate("economy.war_cost", "per year", 0.022, 0.01, 0.035, "moderate",
                        "Collier (1999), On the economic consequences of civil war (general knowledge)",
                        "Growth lost per year while a country is at war"))
    est.append(Estimate("economy.noise_income_slope", "log points per log point of income", noise_slope,
                        noise_slope - 0.1, min(noise_slope + 0.1, 0.0), "moderate", ev,
                        "How passing ups and downs shrink as countries get richer"))
    est.append(Estimate("economy.spell_income_slope", "log points per log point of income", spell_slope,
                        spell_slope - 0.1, min(spell_slope + 0.1, 0.0), "moderate", ev,
                        "How growth spells shrink as countries get richer"))
    annual_sd, spell_override = noise_ref, spell_ref
    est.append(Estimate("economy.country_noise_sd", "per year", annual_sd, annual_sd * 0.8, annual_sd * 1.2,
                        "moderate", ev, "Spread of yearly growth around each country's five-year average at income "
                                        "of about 13,000 dollars: passing ups and downs that later reverse"))
    spell = spell_override
    est.append(Estimate("economy.spell_sd", "per year", spell, spell * 0.8, spell * 1.2, "moderate", ev,
                        "Spread, at income of about 13,000 dollars, of five-year growth that the model does not "
                        "explain: growth spells (miracles, "
                        "lost decades) that persist for years"))
    cols = [i for i, c in enumerate(X) if c in names]
    return est, rep, {"joint": {"economy.growth": joint([names[X[i]][0] for i in cols], draws[:, cols])}}


if __name__ == "__main__":
    e, r, _ = run()
    print(r.markdown())
    for x in e:
        print(x)
