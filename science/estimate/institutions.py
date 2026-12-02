"""Institutions v0: how V-Dem indices move from year to year.

Each index is tested, in logit space, for a lasting part plus a fading part:
    z_t = level_t + dev_t
    level_t = level_{t-1} + lasting shock     (a random walk)
    dev_t   = phi * dev_{t-1} + shock          (deviations that fade at rate phi)
The parameters are fitted to how much the indices change over gaps of 1 to 25
years, 1960-2025. The data put almost all change in a slowly fading part
(phi about 0.97-0.99): countries drift far from their level and return over
decades. The engine anchors each country at its 2025 level, which policies can
move, and draws yearly shocks from real yearly changes, resampled together
across indices, so heavy tails (coups, revolutions) and co-movement are kept.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

from common import Estimate, Report, joint, logit, panel

INDICES = ["polyarchy", "liberal_democracy", "participatory_democracy", "civil_liberties",
           "physical_integrity", "free_expression", "rule_of_law", "political_corruption",
           "judicial_constraints"]
MAX_GAP = 25


def gap_variances(z: pd.DataFrame, col: str) -> np.ndarray:
    out = []
    for k in range(1, MAX_GAP + 1):
        d = z.groupby("code")[col].diff(k)
        out.append(np.nanvar(d))
    return np.array(out)


def fit_components(v: np.ndarray):
    k = np.arange(1, len(v) + 1)

    def resid(theta):
        s_perm, s_dev, phi = theta
        return (k * s_perm ** 2 + 2 * s_dev ** 2 * (1 - phi ** k)) - v

    sol = least_squares(resid, x0=[0.05, 0.2, 0.7], bounds=([0, 0, 0], [1, 3, 0.999]))
    return sol.x


def run():
    p = panel()
    p = p[(p.year >= 1960) & p[INDICES].notna().all(axis=1)].sort_values(["code", "year"])
    z = p[["code", "year"]].copy()
    for c in INDICES:
        z[c] = logit(p[c].to_numpy())
    rep = Report("Institutions: lasting and passing change")
    rep.add(f"{len(z)} country-years, {z.code.nunique()} countries, 1960-2025, in logit space.", "",
            "| Index | Lasting shocks (sd per year) | Fading deviations (sd) | Kept per year (phi) | Half-life (years) | Fit error |",
            "| --- | --- | --- | --- | --- | --- |")
    est, rng, jt = [], np.random.default_rng(3), {}
    groups = list(z.groupby("code"))
    for c in INDICES:
        v = gap_variances(z, c)
        sp, sd, phi = fit_components(v)
        # uncertainty: refit on countries resampled with replacement
        draws = []
        for _ in range(200):
            pick = rng.integers(0, len(groups), len(groups))
            zz = pd.concat([groups[i][1].assign(code=f"{groups[i][0]}_{j}") for j, i in enumerate(pick)])
            draws.append(fit_components(gap_variances(zz, c)))
        draws = np.array(draws)
        k = np.arange(1, MAX_GAP + 1)
        err = np.sqrt(np.mean(((k * sp ** 2 + 2 * sd ** 2 * (1 - phi ** k)) - v) ** 2)) / np.mean(v)
        rep.add(f"| {c} | {sp:.3f} | {sd:.2f} | {phi:.3f} | {np.log(0.5) / np.log(phi):.0f} | {err:.1%} |")
        ev = "This panel: V-Dem v16, 1960-2025; method in science/estimate/institutions.py"
        shock = sd * np.sqrt(1 - phi ** 2)
        shock_draws = draws[:, 1] * np.sqrt(1 - draws[:, 2] ** 2)
        est.append(Estimate.from_draws(f"institutions.{c}_fade", "share kept each year", phi, draws[:, 2],
                                       "moderate", ev, f"Share of a deviation from the anchor left after a year: {c}"))
        est.append(Estimate.from_draws(f"institutions.{c}_shock_sd", "logit points per year", shock, shock_draws,
                                       "moderate", ev, f"Spread of yearly shocks: {c}"))
        jt[f"institutions.{c}"] = joint([f"institutions.{c}_fade", f"institutions.{c}_shock_sd"],
                                        np.column_stack([draws[:, 2], shock_draws]))

    # yearly changes, all indices together, standardised per index: the shapes lasting shocks are drawn from
    dz = z.groupby("code")[INDICES].diff().dropna()
    dz = dz[(dz.abs() < 6).all(axis=1)]
    std = (dz / dz.std()).to_numpy()
    kurt = pd.DataFrame(std, columns=INDICES).kurt().round(1).to_dict()
    corr = np.corrcoef(std.T)
    rep.add("", "Lasting shocks come out at zero for every index: change is captured by deviations that fade "
                "over decades rather than by a pure random walk.", "",
            f"Yearly changes are heavy-tailed (excess kurtosis {min(kurt.values())} to {max(kurt.values())}): "
                "most years barely move, a few move a lot. They also move together "
                f"(median correlation between indices {np.median(corr[np.triu_indices(len(INDICES), 1)]):.2f}). "
                "The engine resamples whole rows of real yearly changes, so both properties carry over.")
    sample = std[rng.choice(len(std), size=min(3000, len(std)), replace=False)]

    # the same changes with the level they started from, for resampling by regime: consolidated democracies and
    # closed autocracies move less than regimes in between
    zz = z.set_index(["code", "year"])
    dzz = zz.groupby(level=0)[INDICES].diff().dropna()
    dzz = dzz[(dzz.abs() < 6).all(axis=1)]
    start_level = p.set_index(["code", "year"])["polyarchy"].groupby(level=0).shift(1).reindex(dzz.index)
    # ... and with the income they started from: at one level of democracy, falls are ten times as frequent in
    # poor countries as in rich ones (research session, 2 December 2026), so the engine draws from changes that
    # started near in level and in income. Maddison income where there is one; elsewhere V-Dem's own series,
    # brought to Maddison's unit by the median ratio of the two where both exist (their logs correlate at 0.98).
    both = p.dropna(subset=["gdp_pc", "gdp_pc_vdem"])
    ratio = float((both.gdp_pc / both.gdp_pc_vdem).median())
    income = p["gdp_pc"].fillna(p["gdp_pc_vdem"] * ratio)
    start_income = income.set_axis(pd.MultiIndex.from_frame(p[["code", "year"]])).groupby(level=0).shift(1).reindex(dzz.index)
    keep = (start_level.notna() & start_income.notna() & (start_income > 0)).to_numpy()
    raw, lv, inc = dzz.to_numpy()[keep], start_level.to_numpy()[keep], start_income.to_numpy()[keep]
    labels = np.array([f"{c} {y}" for c, y in dzz.index[keep]])
    pick = rng.choice(len(raw), size=min(6000, len(raw)), replace=False)
    raw, lv, inc, labels = raw[pick], lv[pick], inc[pick], labels[pick]
    order = np.argsort(lv, kind="stable")
    raw, lv, inc, labels = raw[order], lv[order], inc[order], labels[order]
    bands = [(0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.01)]
    spread = [float(np.median(np.abs(raw[(lv >= a) & (lv < b), 0]))) for a, b in bands]
    rep.add("", "Typical yearly change in polyarchy (median absolute change, logit points) by starting level: "
                + ", ".join(f"{a:.2f}-{min(b, 1):.2f}: {v:.3f}" for (a, b), v in zip(bands, spread))
                + ". The engine draws each country's yearly shock from the 150 real changes that started nearest to "
                  "its own polyarchy and income (a nearest-neighbour bootstrap; Lall and Sharma 1996), centred on "
                  f"their mean. {int(keep.sum())} changes have an income to start from; "
                  f"{int((~keep).sum())} have none and are left out.")
    return est, rep, {"indices": INDICES, "logit_eps": 0.005, "standardised_changes": np.round(sample, 3).tolist(),
                      "changes_by_level": np.round(raw, 4).tolist(), "change_levels": np.round(lv, 4).tolist(),
                      "change_log_incomes": np.round(np.log(inc), 3).tolist(), "change_labels": labels.tolist(),
                      "joint": jt}


if __name__ == "__main__":
    e, r, s = run()
    print(r.markdown())
