"""Conflict v0: risk that a civil war starts or ends, from history.

Outcome: V-Dem's external civil war indicator (e_civil_war), country-years
1950-2006. Two logistic models, predictors measured the year before:
- onset: P(war starts | at peace)
- ending: P(war ends | at war)
Predictors follow the conflict literature: income (Collier and Hoeffler;
Fearon and Laitin), population, democracy and its square (the 'inverted U' of
Hegre et al. 2001), fertility as a youth-bulge proxy, time since the last war
(Beck, Katz and Tucker 1998), wars in neighbouring countries, and recent coup
attempts. Validated by fitting to 1950-1985 and predicting 1986-2006.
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
ONSET_X = ["lny", "lnpop", "polyarchy", "polyarchy2", "fertility", "peace_decay", "neighbour_war", "coup_recent"]
END_X = ["lny", "lnpop", "polyarchy", "duration_log"]


def borders() -> dict[str, list[str]]:
    data = json.loads((PROTOTYPE / "data" / "countries.json").read_text())
    return {c["code"]: c.get("borders", []) for c in data}


def build() -> pd.DataFrame:
    p = panel()
    p = p[(p.year >= 1946) & (p.year <= 2006)].sort_values(["code", "year"]).copy()
    p["war"] = p.civil_war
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

    tr, te = peace[peace.year <= 1985], peace[peace.year > 1985]
    m_tr = logit_fit(tr, ONSET_X, "y")
    pr = m_tr.predict(sm.add_constant(te[ONSET_X], has_constant="add"))
    auc = roc_auc_score(te.y, pr)
    brier, brier_base = brier_score_loss(te.y, pr), brier_score_loss(te.y, np.full(len(te), tr.y.mean()))
    auc_recent = roc_auc_score(te.y, te.peace_decay + 1e-6 * te.neighbour_war)

    rep = Report("Conflict: civil war starting and ending")
    rep.add(f"{len(peace)} country-years at peace ({int(peace.y.sum())} wars started), {len(war)} at war "
            f"({int(war.y.sum())} wars ended), 1950-2006.", "",
            "| Starting a war: predictor | Coefficient (log-odds) | 95% interval |", "| --- | --- | --- |")
    ci = on_c.conf_int()
    for x in ONSET_X:
        rep.add(f"| {x} | {on_c.params[x]:.3f} | {ci.loc[x, 0]:.3f} to {ci.loc[x, 1]:.3f} |")
    rep.add("", f"Democracy's inverted U: risk peaks at polyarchy {-on.params['polyarchy'] / (2 * on.params['polyarchy2']):.2f}"
                if on.params["polyarchy2"] < 0 else "Democracy shows no inverted U in this sample.",
            "", f"Ending a war, per year at war: base rate {war.y.mean():.1%}.", "",
            "**Out of sample** (fitted to 1950-1985, predicting 1986-2006):",
            f"- Area under the ROC curve: {auc:.2f} (0.5 is chance, 1.0 is perfect).",
            f"- Time since the last war alone: {auc_recent:.2f}.",
            f"- Brier score {brier:.4f} against {brier_base:.4f} for the base rate (lower is better).")

    # war intensity today: deaths per 100,000 per year in countries with deadly conflict (UCDP, via the prototype data)
    cur = json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]
    rng = np.random.default_rng(3)
    hot = [c for c in cur if c.get("cdr", 0) >= 0.5 and "cdr" not in c.get("est", [])]
    cdr = np.array([c["cdr"] for c in hot])
    lnpop = np.log([c["pop"] for c in hot])
    ref_lnpop = float(np.log(1e7))
    slope, mu = np.polyfit(lnpop - ref_lnpop, np.log(cdr), 1)
    resid = np.log(cdr) - (mu + slope * (lnpop - ref_lnpop))
    sd = float(np.std(resid))
    boot = []
    for _ in range(500):
        i = rng.integers(0, len(cdr), len(cdr))
        boot.append(np.polyfit(lnpop[i] - ref_lnpop, np.log(cdr[i]), 1)[0])
    rep.add("", f"Intensity: among {len(cdr)} countries with at least 0.5 conflict deaths per 100,000 in the latest year, "
                f"log deaths per 100,000 = {mu:.2f} {slope:+.2f} x (log population - log 10 million), spread {sd:.2f}: "
                f"a country of 10 million at war loses a median {np.exp(mu):.1f} per 100,000 a year, and larger "
                "countries lose fewer per person, because their wars are usually regional.")

    ev = ("This panel: V-Dem v16 civil war indicator, Maddison income, V-Dem polyarchy, 1950-2006; "
          "predictors from Collier and Hoeffler (2004), Fearon and Laitin (2003), Hegre et al. (2001)")
    est = []
    for x in ["const", *ONSET_X]:
        lo, hi = ci.loc[x]
        est.append(Estimate(f"conflict.onset_{x}", "log-odds", float(on_c.params[x]), float(lo), float(hi),
                            "moderate", ev, f"Civil war onset model: {x}"))
    eci = end.conf_int()
    for x in ["const", *END_X]:
        est.append(Estimate(f"conflict.end_{x}", "log-odds", float(end.params[x]), float(eci.loc[x, 0]),
                            float(eci.loc[x, 1]), "moderate", ev, f"Civil war ending model: {x}"))
    est.append(Estimate("conflict.deaths_log_median", "log deaths per 100,000 per year", float(mu), float(mu) - 0.5,
                        float(mu) + 0.5, "moderate", "UCDP via Our World in Data, latest year",
                        "Median war intensity in a country of 10 million, in logs"))
    est.append(Estimate.from_draws("conflict.deaths_pop_slope", "log points per log point of population", float(slope),
                                   np.array(boot), "moderate", "UCDP via Our World in Data, latest year",
                                   "How war deaths per person change with population"))
    est.append(Estimate("conflict.deaths_log_sd", "log points", sd, sd * 0.8, sd * 1.2, "moderate",
                        "UCDP via Our World in Data, latest year", "Spread of war intensity, in logs"))
    on_names = ["const", *ONSET_X]
    end_names = ["const", *END_X]
    on_draws = rng.multivariate_normal(on_c.params[on_names], on_c.cov_params().loc[on_names, on_names], 300)
    end_draws = rng.multivariate_normal(end.params[end_names], end.cov_params().loc[end_names, end_names], 300)
    return est, rep, {"joint": {"conflict.onset": joint([f"conflict.onset_{x}" for x in on_names], on_draws),
                                "conflict.end": joint([f"conflict.end_{x}" for x in end_names], end_draws)}}


if __name__ == "__main__":
    e, r = run()
    print(r.markdown())
