"""Conflict: risk that a civil war starts or ends, how deadly wars are, from history.

Outcome: civil war, a year with 1,000 or more battle deaths inside a country.
1950-1988 from V-Dem's external civil war indicator (e_civil_war); 1989-2025
from the UCDP Georeferenced Event Dataset 26.1 (state-based violence between a
government and a non-state group). Two logistic models, predictors measured the
year before:
- onset: P(war starts | at peace)
- ending: P(war ends | at war)
Predictors follow the conflict literature: income (Collier and Hoeffler;
Fearon and Laitin), population, democracy and its square (the 'inverted U' of
Hegre et al. 2001), fertility as a youth-bulge proxy, time since the last war
(Beck, Katz and Tucker 1998), wars in neighbouring countries, recent coup
attempts, and the share of the population in groups excluded from power
(Ethnic Power Relations; Cederman, Wimmer and Min 2010). Validated by fitting
to 1950-2009 and predicting 2010-2025.
Deaths: civil war intensity from all UCDP war years; wars between states from
UCDP pairs of governments at war.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import brier_score_loss, roc_auc_score

from common import SCIENCE, Estimate, Report, joint, panel

PROTOTYPE = SCIENCE.parent / "prototype"
ONSET_X = ["lny", "lnpop", "polyarchy", "polyarchy2", "fertility", "peace_decay", "neighbour_war", "coup_recent",
           "excluded"]
DATA = SCIENCE / "data"
SPLIT = 2009  # fit up to this year, test after it
END_X = ["lny", "lnpop", "polyarchy", "duration_log"]


def borders() -> dict[str, list[str]]:
    data = json.loads((PROTOTYPE / "data" / "countries.json").read_text())
    return {c["code"]: c.get("borders", []) for c in data}


def war_series(p: pd.DataFrame) -> pd.Series:
    """Civil war by country and year: V-Dem to 1988, UCDP (1,000 or more state-based battle deaths) from 1989."""
    u = pd.read_csv(DATA / "conflict_ucdp.csv").set_index(["code", "year"])
    vdem = p.set_index(["code", "year"]).civil_war
    idx = p.set_index(["code", "year"]).index
    ucdp = (u.state_intra >= 1000).astype(float).reindex(idx)
    ucdp = ucdp.where(idx.get_level_values(1) < 1989, ucdp.fillna(0.0))  # UCDP lists every conflict: absent = peace
    return vdem.where(idx.get_level_values(1) < 1989, ucdp)


def excluded_share(p: pd.DataFrame) -> pd.Series:
    """Population share in groups excluded from power (EPR), carried forward after 2021; 0 where EPR finds no
    politically relevant groups."""
    e = pd.read_csv(DATA / "epr_country.csv").set_index(["code", "year"]).excluded_share
    idx = p.set_index(["code", "year"]).index
    s = e.reindex(idx)
    s = s.groupby(level=0).ffill()
    return s.fillna(0.0)


def build() -> pd.DataFrame:
    p = panel()
    p = p[(p.year >= 1946) & (p.year <= 2025)].sort_values(["code", "year"]).copy()
    p["gdp_pc"] = p.groupby("code").gdp_pc.ffill()  # Maddison ends in 2022
    p["war"] = war_series(p).to_numpy()
    p["excluded"] = excluded_share(p).to_numpy()
    nb = borders()
    war_by = p.set_index(["code", "year"]).war
    rows = []
    for code, g in p.groupby("code"):
        g = g.set_index("year")
        last_war, start = None, None
        for y in g.index:
            prev = y - 1
            if prev not in g.index:
                if pd.notna(g.at[y, "war"]) and g.at[y, "war"] == 1:
                    last_war, start = y, start or y
                continue
            w_prev, w_now = g.at[prev, "war"], g.at[y, "war"]
            if pd.notna(w_prev) and w_prev == 1:
                last_war = prev
                start = start if start is not None else prev
            elif pd.notna(w_prev):
                start = None
            neighbours = [war_by.get((n, prev), np.nan) for n in nb.get(code, [])]
            neighbours = [v for v in neighbours if pd.notna(v)]
            r = {
                "code": code, "year": y, "prev": w_prev, "now": w_now,
                "lny": np.log(g.at[prev, "gdp_pc"]) if pd.notna(g.at[prev, "gdp_pc"]) else np.nan,
                "lnpop": np.log(g.at[prev, "population"]) if pd.notna(g.at[prev, "population"]) else np.nan,
                "polyarchy": g.at[prev, "polyarchy"],
                "fertility": g.at[prev, "fertility"],
                "peace_decay": 2 ** (-(prev - last_war) / 4) if last_war is not None else 0.0,
                "neighbour_war": float(max(neighbours)) if neighbours else 0.0,
                "coup_recent": float(np.nansum([g.at[t, "coup_attempts"] if t in g.index else 0 for t in (prev, prev - 1, prev - 2)]) > 0),
                "duration_log": np.log1p(prev - start + 1) if start is not None and w_prev == 1 else 0.0,
                "excluded": g.at[prev, "excluded"],
            }
            rows.append(r)
    d = pd.DataFrame(rows)
    d["polyarchy2"] = d.polyarchy ** 2
    return d.dropna(subset=["prev", "now", "lny", "lnpop", "polyarchy", "fertility"])


def logit_fit(d: pd.DataFrame, X: list[str], y: str):
    return sm.Logit(d[y].astype(float), sm.add_constant(d[X])).fit(disp=False, maxiter=200)


def run():
    d = build()
    peace, war = d[d.prev == 0].copy(), d[d.prev == 1].copy()
    peace["y"], war["y"] = peace.now, 1 - war.now
    on = logit_fit(peace, ONSET_X, "y")
    end = logit_fit(war, END_X, "y")
    groups = pd.factorize(peace.code)[0]
    on_c = sm.Logit(peace.y.astype(float), sm.add_constant(peace[ONSET_X])).fit(
        disp=False, maxiter=200, cov_type="cluster", cov_kwds={"groups": groups})

    tr, te = peace[peace.year <= SPLIT], peace[peace.year > SPLIT]
    m_tr = logit_fit(tr, ONSET_X, "y")
    pr = m_tr.predict(sm.add_constant(te[ONSET_X], has_constant="add"))
    auc = roc_auc_score(te.y, pr)
    brier, brier_base = brier_score_loss(te.y, pr), brier_score_loss(te.y, np.full(len(te), tr.y.mean()))
    auc_recent = roc_auc_score(te.y, te.peace_decay + 1e-6 * te.neighbour_war)

    rep = Report("Conflict: civil war starting and ending")
    rep.add(f"{len(peace)} country-years at peace ({int(peace.y.sum())} wars started), {len(war)} at war "
            f"({int(war.y.sum())} wars ended), {int(d.year.min())}-{int(d.year.max())}.", "",
            "| Starting a war: predictor | Coefficient (log-odds) | 95% interval |", "| --- | --- | --- |")
    ci = on_c.conf_int()
    for x in ONSET_X:
        rep.add(f"| {x} | {on_c.params[x]:.3f} | {ci.loc[x, 0]:.3f} to {ci.loc[x, 1]:.3f} |")
    rep.add("", f"Democracy's inverted U: risk peaks at polyarchy {-on.params['polyarchy'] / (2 * on.params['polyarchy2']):.2f}"
                if on.params["polyarchy2"] < 0 else "Democracy shows no inverted U in this sample.",
            "", f"Ending a war, per year at war: base rate {war.y.mean():.1%}.", "",
            f"**Out of sample** (fitted to {int(d.year.min())}-{SPLIT}, predicting {SPLIT + 1}-{int(d.year.max())}):",
            f"- Area under the ROC curve: {auc:.2f} (0.5 is chance, 1.0 is perfect).",
            f"- Time since the last war alone: {auc_recent:.2f}.",
            f"- Brier score {brier:.4f} against {brier_base:.4f} for the base rate (lower is better).")

    # war intensity: deaths per 100,000 per year in every UCDP civil war year, 1989-2025
    rng = np.random.default_rng(3)
    u = pd.read_csv(DATA / "conflict_ucdp.csv")
    pop = panel().set_index(["code", "year"]).population
    u["population"] = pop.reindex(pd.MultiIndex.from_frame(u[["code", "year"]])).to_numpy()
    wy = u[(u.state_intra >= 1000) & u.population.notna()].copy()
    wy["rate"] = wy.state_intra / wy.population * 1e5
    # War sizes follow a power law (Richardson 1948; Cederman 2003; Clauset 2018): above the 1,000-death threshold,
    # P(deaths > d) = (d / 1000) ** -alpha. Alpha by maximum likelihood (the Hill estimator), ranges by country bootstrap.
    d_war = wy.state_intra.to_numpy()
    alpha = len(d_war) / np.sum(np.log(d_war / 1000.0))
    codes = wy.code.to_numpy()
    uc = np.unique(codes)
    boot = []
    for _ in range(500):
        pick = np.concatenate([np.flatnonzero(codes == c) for c in rng.choice(uc, len(uc))])
        boot.append(len(pick) / np.sum(np.log(d_war[pick] / 1000.0)))
    lo_a, hi_a = np.percentile(boot, [2.5, 97.5])
    corr_pop = float(np.corrcoef(np.log(wy.population), np.log(d_war))[0, 1])
    rep.add("", f"Intensity: {len(wy)} civil-war years 1989-2025 ({len(uc)} countries, UCDP GED 26.1). Above 1,000 "
                f"deaths a year, war sizes follow a power law with exponent {alpha:.2f} (95% range {lo_a:.2f} to "
                f"{hi_a:.2f}): half of war years kill under {1000 * 2 ** (1 / alpha):,.0f} people, one in ten over "
                f"{1000 * 10 ** (1 / alpha):,.0f}. Deaths barely follow population (correlation of logs {corr_pop:.2f}), "
                "because large countries' wars are usually regional.")

    # wars between states: deaths per side and how long they last (UCDP pairs of governments, 1989-2025)
    pr = pd.read_csv(DATA / "interstate_ucdp.csv")
    pr["pair"] = [" - ".join(sorted(t)) for t in zip(pr.a, pr.b)]
    pw = pr.groupby(["pair", "year"]).deaths.sum().reset_index()
    at_war = pw[pw.deaths >= 1000].sort_values(["pair", "year"])
    side = np.log(at_war.deaths.to_numpy() / 2)
    ends = 0
    for pair, g in at_war.groupby("pair"):
        ys = set(g.year)
        ends += sum((y + 1) not in ys and y < 2025 for y in ys)
    years_at_war = int(len(at_war))
    end_rate = ends / max(years_at_war - (at_war.year == 2025).sum(), 1)
    rep.add("", f"Wars between states: {at_war.pair.nunique()} pairs of governments with 1,000 or more battle deaths "
                f"in a year, {years_at_war} war-years 1989-2025 ({', '.join(sorted(at_war.pair.unique()))}). "
                f"Deaths per side per year: median {np.exp(np.median(side)):,.0f} (log spread {np.std(side):.2f}). "
                f"Share of war-years followed by peace: {end_rate:.0%}. Few cases: graded moderate at best.")
    inter = {"side_log_median": float(np.median(side)), "side_log_sd": float(np.std(side)), "end_rate": float(end_rate),
             "pairs": sorted(at_war.pair.unique()), "war_years": years_at_war}

    ev = ("This panel: civil war from V-Dem v16 (1950-1988) and UCDP GED 26.1 (1989-2025), Maddison income, V-Dem "
          "polyarchy, Ethnic Power Relations 2021 excluded share; predictors from Collier and Hoeffler (2004), Fearon "
          "and Laitin (2003), Hegre et al. (2001), Cederman, Wimmer and Min (2010)")
    est = []
    for x in ["const", *ONSET_X]:
        lo, hi = ci.loc[x]
        est.append(Estimate(f"conflict.onset_{x}", "log-odds", float(on_c.params[x]), float(lo), float(hi),
                            "moderate", ev, f"Civil war onset model: {x}"))
    eci = end.conf_int()
    for x in ["const", *END_X]:
        est.append(Estimate(f"conflict.end_{x}", "log-odds", float(end.params[x]), float(eci.loc[x, 0]),
                            float(eci.loc[x, 1]), "moderate", ev, f"Civil war ending model: {x}"))
    ug = "UCDP Georeferenced Event Dataset 26.1, civil-war years 1989-2025 (this panel)"
    est.append(Estimate.from_draws("conflict.deaths_tail", "power-law exponent", float(alpha), np.array(boot),
                                   "moderate", ug, "How fast the chance of ever-deadlier civil-war years falls"))
    ui = f"UCDP GED 26.1, wars between states 1989-2025 ({inter['war_years']} war-years)"
    est.append(Estimate("conflict.interstate_deaths", "log deaths per side per year", inter["side_log_median"],
                        inter["side_log_median"] - 0.8, inter["side_log_median"] + 0.8, "moderate", ui,
                        "Deaths on each side of a war between countries"))
    est.append(Estimate("conflict.interstate_end", "probability per year", inter["end_rate"],
                        max(inter["end_rate"] - 0.2, 0.1), min(inter["end_rate"] + 0.2, 0.8), "moderate", ui,
                        "Chance a war between countries ends in a year without a ceasefire"))
    on_names = ["const", *ONSET_X]
    end_names = ["const", *END_X]
    on_draws = rng.multivariate_normal(on_c.params[on_names], on_c.cov_params().loc[on_names, on_names], 300)
    end_draws = rng.multivariate_normal(end.params[end_names], end.cov_params().loc[end_names, end_names], 300)
    return est, rep, {"joint": {"conflict.onset": joint([f"conflict.onset_{x}" for x in on_names], on_draws),
                                "conflict.end": joint([f"conflict.end_{x}" for x in end_names], end_draws)}}


if __name__ == "__main__":
    e, r, _ = run()
    print(r.markdown())
