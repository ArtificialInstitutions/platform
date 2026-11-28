"""Education, public finance, distribution and wellbeing, version 0."""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm

from ..module import Module, Slot
from ..params import Grade
from ..science import Science
from .common import design


class Education(Module):
    """Average years of schooling rise towards a ceiling, faster where schooling is low.

    A design stand-in: world mean schooling rose by about 0.08 years a year since 1950
    (Barro and Lee 2013). To be estimated from the V-Dem education series in the next version.
    """
    name = "education"
    slot = Slot.EDUCATION_LABOUR
    reads = frozenset({"channel:schooling"})
    writes = frozenset({"schooling", "schooling_path"})
    parameters = (
        design("education.gain_at_zero", "years per year", 0.06, 0.1, 0.15,
               "Barro and Lee (2013): world mean schooling rose by about 0.08 years a year since 1950. Design range.",
               "Yearly gain in average schooling where it is near zero"),
        design("education.ceiling", "years", 13.0, 14.5, 16.0,
               "The most schooled countries average 13-14 years (Barro and Lee 2013). Design range.",
               "Level at which average schooling stops rising"),
    )

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        path = st["schooling_path"]
        path = path + p["education.gain_at_zero"] * np.clip(1.0 - path / p["education.ceiling"], 0.0, 1.0)
        st["schooling_path"] = path
        st["schooling"] = np.clip(path + st["channel:schooling"], 0.0, 20.0)


class PublicFinance(Module):
    """Debt added by policy since 2025, with interest, war costs and debt crises.

    Starting debt is not yet in the data (IMF), so this module tracks only what
    policies add. A debt crisis becomes likely when added debt is large.
    """
    name = "public_finance"
    slot = Slot.PUBLIC_FINANCE
    reads = frozenset({"policy_spending", "policy_revenue", "gdp_pc_growth", "population_growth",
                       "interstate_wars"})
    writes = frozenset({"extra_debt", "fiscal_balance", "fiscal_crisis", "fiscal_crisis_hit"})
    event_types = frozenset({"shock", "threshold"})
    parameters = (
        design("public_finance.real_rate", "per year", 0.0, 0.02, 0.04,
               "Average real interest on government debt in rich countries, 1990-2020, about 1-3% "
               "(general knowledge, to verify).", "Real interest rate on added debt", grade=Grade.MODERATE),
        design("public_finance.risk_premium", "per year per point of debt above 60%", 0.0001, 0.0004, 0.0008,
               "Each point of debt raises long-term rates by about 3-5 basis points (Laubach 2009).",
               "Extra interest as added debt grows", grade=Grade.MODERATE),
        design("public_finance.crisis_debt", "% of GDP", 60.0, 100.0, 150.0,
               "Added debt at which a debt crisis becomes as likely as not within a decade. Where crises start is "
               "disputed (Reinhart and Rogoff 2010; Herndon, Ash and Pollin 2014).", "Debt level that makes crises "
               "likely", grade=Grade.CONTESTED),
        design("public_finance.crisis_cost", "share of income", 0.03, 0.06, 0.1,
               "Debt crises cost several per cent of output (Reinhart and Rogoff 2009; Furceri and Zdzienicka 2012).",
               "Income lost in each of the crisis years", grade=Grade.MODERATE),
        design("public_finance.war_spending", "% of GDP per war", 1.0, 3.0, 8.0,
               "Military spending rises sharply in interstate wars (SIPRI, general knowledge). Design range.",
               "Extra spending for each war with another country"),
    )

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        balance = st["policy_revenue"] - st["policy_spending"] - p["public_finance.war_spending"] * st["interstate_wars"]
        debt = st["extra_debt"]
        g = st["gdp_pc_growth"] + st["population_growth"]
        rate = p["public_finance.real_rate"] + p["public_finance.risk_premium"] * np.maximum(debt - 60.0, 0.0)
        rate = np.minimum(rate, 0.12)  # beyond this, lenders stop lending: the crisis below takes over
        debt = np.clip(debt * (1.0 + rate - np.clip(g, -0.3, 0.3)) - balance, -50.0, 400.0)
        crisis = st["fiscal_crisis"]
        # a crisis is as likely as not within ten years once added debt reaches the threshold
        hazard = 1.0 - 0.5 ** (1.0 / 10.0)
        p_start = hazard / (1.0 + np.exp(-(debt - p["public_finance.crisis_debt"]) / 15.0))
        u = rng.random(len(debt))
        start = (crisis <= 0) & (u < p_start)
        hit = np.where(crisis > 0, p["public_finance.crisis_cost"], 0.0)
        for i in np.flatnonzero(start):
            ctx.emit("shock", country=st.countries[i], magnitude=float(debt[i]),
                     data={"kind": "debt_crisis", "extra_debt": round(float(debt[i]), 1)})
        debt = np.where(start, debt * 0.75, debt)  # restructuring writes off part of the debt
        st["fiscal_crisis"] = np.where(start, 3.0, np.maximum(crisis - 1.0, 0.0))
        st["fiscal_crisis_hit"] = hit
        st["extra_debt"] = debt
        st["fiscal_balance"] = balance


def poverty_share(gdp_pc, gini, link, line=3.0):
    """Share below the line, with lognormal incomes whose spread follows the Gini (0-1)."""
    sigma = math.sqrt(2) * norm.ppf((np.clip(gini, 0.05, 0.95) + 1) / 2)
    mu = np.log(link * np.asarray(gdp_pc) / 365.0) - sigma ** 2 / 2
    return norm.cdf((math.log(line) - mu) / sigma)


def fit_survey_link(gdp_pc, gini, poverty) -> np.ndarray:
    """Each country's survey-to-GDP link that reproduces its measured poverty; NaN where poverty is too low to tell."""
    out = np.full(len(gdp_pc), np.nan)
    for i, (y, g, pv) in enumerate(zip(gdp_pc, gini, poverty)):
        if not 0.002 <= pv <= 0.95:
            continue
        lo, hi = 0.02, 5.0
        for _ in range(60):
            mid = math.sqrt(lo * hi)
            if poverty_share(y, g, mid) > pv:
                lo = mid
            else:
                hi = mid
        out[i] = math.sqrt(lo * hi)
    return out


class Distribution(Module):
    """Gini and extreme poverty ($3.00 a day, 2021 PPP).

    Gini stays at its 2025 level unless policy moves it: the data show no reliable
    trend with income (the Kuznets curve is contested). Poverty follows income and
    Gini through lognormal incomes, with each country's survey link fitted to 2025.
    """
    name = "distribution"
    slot = Slot.DISTRIBUTION
    reads = frozenset({"gdp_pc", "gini_start", "survey_link", "channel:inequality"})
    writes = frozenset({"gini", "extreme_poverty"})

    def __init__(self, science: Science):
        self.parameters = (science["distribution.survey_link"],)

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        gini = np.clip(st["gini_start"] + st["channel:inequality"], 0.15, 0.75)
        link = np.where(np.isnan(st["survey_link"]), p["distribution.survey_link"], st["survey_link"])
        st["gini"] = gini
        st["extreme_poverty"] = poverty_share(st["gdp_pc"], gini, link)


class Wellbeing(Module):
    """Life satisfaction (0-10) and the Human Development Index.

    Satisfaction follows income, health, civil liberties and corruption, estimated
    across countries in science/estimate/wellbeing.py, plus each country's 2025 gap
    to that equation. The corruption coefficient comes out positive once the
    other terms are held fixed; it is graded contested and its range spans zero.
    """
    name = "wellbeing"
    slot = Slot.PUBLIC_OPINION
    reads = frozenset({"gdp_pc", "life_expectancy", "civil_liberties", "political_corruption", "schooling",
                       "channel:wellbeing", "civil_war", "interstate_wars"})
    writes = frozenset({"life_satisfaction", "hdi", "satisfaction_residual", "hdi_ratio"})

    def __init__(self, science: Science):
        self.parameters = (*science.prefixed("wellbeing."),
                           design("wellbeing.war_effect", "ladder points", -1.5, -0.6, -0.2,
                                  "Life satisfaction falls sharply in war (Ukraine 2022, Gallup World Poll; "
                                  "general knowledge). Design range.", "Change in life satisfaction during a war"))

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        model = (p["wellbeing.satisfaction_const"]
                 + p["wellbeing.satisfaction_log_income"] * (np.log(st["gdp_pc"]) - 9.5)
                 + p["wellbeing.satisfaction_life_expectancy"] * (st["life_expectancy"] - 72.0)
                 + p["wellbeing.satisfaction_civil_liberties"] * st["civil_liberties"]
                 + p["wellbeing.satisfaction_corruption"] * st["political_corruption"])
        at_war = (st["civil_war"] > 0) | (st["interstate_wars"] > 0)
        resid = st["satisfaction_residual"]
        if np.isnan(resid).any():
            resid = np.where(np.isnan(resid), st["life_satisfaction"] - model - p["wellbeing.war_effect"] * at_war,
                             resid)
            st["satisfaction_residual"] = resid
        st["life_satisfaction"] = np.clip(model + resid + st["channel:wellbeing"] + p["wellbeing.war_effect"] * at_war,
                                          0.0, 10.0)
        hdi = self._hdi(st)
        ratio = st["hdi_ratio"]
        if np.isnan(ratio).any():
            ratio = np.where(np.isnan(ratio), st["hdi"] / hdi, ratio)
            st["hdi_ratio"] = ratio
        st["hdi"] = np.clip(hdi * ratio, 0.0, 1.0)

    @staticmethod
    def _hdi(st):
        """UNDP's formula, with mean years of schooling standing in for both education terms."""
        health = np.clip((st["life_expectancy"] - 20.0) / 65.0, 0.01, 1.0)
        edu = np.clip(st["schooling"] / 15.0, 0.01, 1.0)
        income = np.clip((np.log(st["gdp_pc"]) - math.log(100.0)) / (math.log(75000.0) - math.log(100.0)), 0.01, 1.0)
        return (health * edu * income) ** (1.0 / 3.0)
