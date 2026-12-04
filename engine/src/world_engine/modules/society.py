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


SAVINGS_FLOOR = -300.0  # % of GDP: the most a public fund can hold


class PublicFinance(Module):
    """Public debt from the IMF's 2025 figures, moved by policy, interest and growth.

    Each year:
        primary balance = the budget without the programme of a government in the match
                          + the balance of every policy that government chose, minus war spending
                          + cuts forced while the country is shut out of capital markets
        debt next year  = debt x (1 + real interest - growth) - primary balance

    The budget without the programme follows what real governments have done: it moves from its 2025 level
    towards the balance that holds debt steady, and answers debt above the 2025 level and growth (fiscal
    reaction, Bohn 1998, estimated on IMF data 1990-2025). It stops at the surplus real governments have been
    able to hold, and tightening costs income.

    Where a government in the match decides, that response answers only the debt the country would have had
    without that government's programme (decision 141). Nothing answers the debt the programme itself makes:
    it is the government's to deal with, and if it does not, the country ends in a crisis. A government that
    changes nothing therefore stays on the country's usual course.

    Real interest paid on the debt starts at each country's 2025 rate (IMF interest paid over debt, less
    inflation). New debt costs a world rate plus a risk premium that grows with debt, and the rate paid on the
    whole debt moves to that as the debt is rolled over. A default resets it to the world rate: what is left of
    the debt has been restructured. A debt crisis becomes likely when debt rises far above the level
    markets accepted in 2025, and sooner in poorer countries ('debt intolerance', Reinhart, Rogoff and Savastano
    2003); the chance keeps rising with debt. A crisis costs income for three years, writes off part of the debt,
    and shuts the country out of capital markets for some years: while it is shut out it cannot run a deficit
    before interest, and what its budget lacks is cut, at a cost to income. The cut falls first on the
    government's own spending programme, which then buys that much less. When the years shut out are over,
    lenders come back step by step: for some years more the country can borrow only a limited deficit.

    Ageing weighs on the budget. Each point by which the share of people aged 65 and over rises above its 2025
    level adds to public spending on pensions, health and care, more where income is higher and such systems
    cover more people. Nobody decides it; the usual response of governments answers the debt it makes, and a
    government in the match can answer it sooner, for example with its setting for pensions.

    Once a government has made its last decision, its country is answered like any country nobody governs: the
    usual response of governments takes up the whole debt and the whole budget, the programme's included: it
    moves the whole primary balance towards its target at its usual pace and up to its usual limit, and what that
    needs is taken from the programme the government left, which then buys that much less (decision 184).
    """
    name = "public_finance"
    slot = Slot.PUBLIC_FINANCE
    reads = frozenset({"policy_spending", "policy_revenue", "gdp_pc_growth", "population_growth", "gdp_pc_growth_recent",
                       "interstate_wars", "gdp_pc", "debt_start", "primary_balance_start", "governed", "released",
                       "share_65_plus"})
    writes = frozenset({"debt", "debt_shadow", "real_interest_shadow", "extra_debt", "primary_balance", "real_interest", "fiscal_balance", "fiscal_crisis",
                        "fiscal_crisis_hit", "budget_inherited", "consolidation", "forced_cut", "market_exclusion",
                        "borrowing_rate", "programme_funded", "ageing_cost", "share_65_start", "market_reentry"})
    event_types = frozenset({"shock"})

    def __init__(self, science: Science):
        self.parameters = (
            *science.prefixed("public_finance."),
            design("public_finance.real_rate", "per year", 0.0, 0.015, 0.035,
                   "Long-run real interest on public debt: about 1-2% in advanced economies since 2000, higher before "
                   "(general knowledge, to verify).", "World real interest rate that countries' rates move towards",
                   grade=Grade.CONTESTED),
            design("public_finance.rate_half_life", "years", 3.0, 8.0, 15.0,
                   "How fast a country's 2025 real rate moves to the world rate as debt rolls over. Design range.",
                   "Half-life of the gap between a country's real rate and the world rate"),
            design("public_finance.risk_premium", "per year per point of debt above 2025", 0.0001, 0.0004, 0.0008,
                   "Each point of projected debt raises long-term rates by 3 to 4 basis points (Laubach 2009, checked 2026-11-28).",
                   "Extra interest as debt rises above its 2025 level", grade=Grade.MODERATE),
            design("public_finance.crisis_margin", "% of GDP", 30.0, 60.0, 100.0,
                   "Rise in debt above the 2025 level, in a rich country, at which a crisis becomes as likely as not "
                   "within a decade. A design choice: no study read gives this number. Reinhart and Rogoff 2010 "
                   "and Herndon, Ash and Pollin 2014, cited here before, dispute what high debt does to growth, "
                   "not where crises start (docs/research/sensitivity-2026-12.md, item 3). With this margin, where "
                   "nobody governs, a debt crisis starts in about 0.1% of country-years in rich countries, 0.5% "
                   "in middle-income and 1% in poor ones (five worlds of 48 years); the record has 1% to 1.7% "
                   "for all countries (docs/research/answers-2026-12-02.md, 2). "
                   "Above the margin the "
                   "chance keeps rising in step with debt, up to one in two a year; that shape is a design "
                   "choice too.", "Debt rise that makes a crisis likely"),
            design("public_finance.tolerance_income", "elasticity", 0.5, 0.8, 1.1,
                   "How much more debt a richer country can carry before a crisis: the margin is multiplied by "
                   "income per person over 40,000 dollars to this power, between 0.3 and 2.5 times. Poorer "
                   "countries have defaulted at debts that rich countries carry without trouble (debt "
                   "intolerance, Reinhart, Rogoff and Savastano 2003). The size is a design choice, set so that "
                   "with nobody governing a debt crisis starts in about 0.1% of country-years in rich countries: "
                   "since 1970 Greece is almost the only rich country that defaulted (general knowledge, to "
                   "verify). Before this change the power was 0.3 and Italy defaulted in half the worlds.",
                   "How strongly the debt a country can carry rises with its income", grade=Grade.CONTESTED),
            design("public_finance.crisis_base", "chance a year", 0.004, 0.01, 0.018,
                   "Chance of a debt crisis each year in a poor country with debt of half its income, from causes "
                   "the engine does not model: debt in foreign currency, commodity prices, lending that stops. "
                   "It fades to nothing at an income of 25,000 dollars and grows with the debt, up to twice. It "
                   "is set so that crises in poor countries are about as frequent as in the record: 1% to 1.7% "
                   "of country-years for all countries (docs/research/answers-2026-12-02.md, 2). A frequency "
                   "matched, not a cause explained.",
                   "Yearly chance of a debt crisis from causes outside the model, in a poor country", grade=Grade.CONTESTED),
            design("public_finance.crisis_onset_width", "share of the margin", 0.06, 0.12, 0.2,
                   "How fast the chance of a crisis falls away below the margin, as a share of the margin. Before "
                   "this change the width was 15 points of GDP whatever the margin, which gave a country at "
                   "its 2025 debt a chance of a quarter of a percent a year. A design choice.",
                   "How sharply the chance of a crisis rises as debt nears the margin"),
            design("public_finance.crisis_cost", "share of income", 0.013, 0.035, 0.06,
                   "Three crisis years at the central value lose about 10% of income, the loss found eight years "
                   "after a debt crisis by Furceri and Zdzienicka (2012); the range runs from about 4% to the 18% "
                   "the engine used before. Studies disagree on the size and on whether income recovers "
                   "(Reinhart and Rogoff 2009); here it does not. Checked by the research session, "
                   "docs/research/sensitivity-2026-12.md, item 1.",
                   "Income lost in each of the crisis years", grade=Grade.CONTESTED),
            design("public_finance.war_spending", "% of GDP per war", 1.0, 3.0, 8.0,
                   "Military spending rises sharply in wars between states (SIPRI, general knowledge). Design range.",
                   "Extra spending for each war with another country"),
            design("public_finance.surplus_limit", "% of GDP", 2.0, 3.5, 5.0,
                   "The largest surplus before interest that the usual response of governments reaches. A surplus of "
                   "at least 5% of GDP held for ten years is found three times among high- and middle-income "
                   "countries (Eichengreen and Panizza (2016), from the abstract). The value is a design choice "
                   "below that mark.", "Largest surplus the usual response of governments reaches"),
            design("public_finance.tightening_cost", "share of income per % of GDP", 0.0, 0.005, 0.01,
                   "Income lost for each point of GDP by which a budget is tightened without a policy that names "
                   "how: the usual response of governments, and cuts forced while nothing can be borrowed. "
                   "Tightening lowers demand and income in the short term (Guajardo, Leigh and Pescatori (2014), "
                   "from the abstract); how much and for how long is disputed. The loss lasts as long as the "
                   "tightening does. The size is a design choice.",
                   "Income lost per point of unchosen budget tightening", grade=Grade.CONTESTED),
            design("public_finance.write_off", "share of debt", 0.25, 0.40, 0.55,
                   "Share of the debt written off in a default. Creditors' losses in the restructurings of 1970 to "
                   "2010 are measured by Cruces and Trebesch (2013); the research session reports about 37% on "
                   "average there and about 45% over two centuries (docs/research/first-match-2026-12.md, 3.3). "
                   "Each default draws its own share within 10 points of this value.",
                   "Share of debt written off in a default", grade=Grade.MODERATE),
            design("public_finance.exclusion_years", "years", 2.0, 5.0, 9.0,
                   "Years a country cannot borrow after a default. Larger losses for creditors go with longer "
                   "exclusion from capital markets (Cruces and Trebesch (2013), from the abstract). The length is "
                   "a design choice, and the research session grades it contested: the study gives no number of "
                   "years (docs/research/answers-2026-12-02.md, 1).",
                   "Years shut out of capital markets after a default", grade=Grade.CONTESTED),
            design("public_finance.reentry_years", "years", 1.0, 3.0, 6.0,
                   "Years after the exclusion during which lenders take only a limited deficit. Countries return "
                   "to capital markets gradually after a restructuring. The length is a design choice.",
                   "Years of limited borrowing after a country returns to capital markets"),
            design("public_finance.reentry_deficit", "% of GDP", 1.5, 3.0, 5.0,
                   "The deficit before interest that can be borrowed in the years of return. A design choice.",
                   "Largest deficit that can be borrowed in the years of return to capital markets"),
            design("public_finance.ageing_cost", "% of GDP per point of people aged 65 and over", 0.0, 0.05, 0.15,
                   "Public spending on pensions, health and long-term care added by each point by which the share "
                   "of people aged 65 and over rises above its 2025 level, in a rich country. In the European "
                   "Union such spending is about a quarter of GDP with a fifth of people over 65, but under "
                   "today's laws it is projected to rise far less than in step with ageing, because pension "
                   "reforms lower what each pensioner gets: the Ageing Report, European Commission (2024), general "
                   "knowledge, to verify. The value is what is left after the reforms governments usually make; the "
                   "range runs from full offset to little reform. Poorer countries, whose "
                   "systems cover fewer people, get a smaller share of it: a design choice.",
                   "Public spending added by each point of ageing", grade=Grade.CONTESTED),
        )

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        debt = st["debt"]
        # After its government's last decision a country is answered like any country nobody governs: the usual
        # response of governments takes up the whole debt, the programme's included (decision 184). Before
        # 4 December 2026 nothing answered that debt in the 24 years after the last decision, and countries
        # defaulted again and again.
        governed = (st["governed"] > 0) & (st["released"] <= 0)
        g = np.clip(st["gdp_pc_growth"] + st["population_growth"], -0.3, 0.3)
        rho, beta, gamma = (p["public_finance.balance_persistence"], p["public_finance.debt_response"],
                            p["public_finance.growth_response"])
        fade = 0.5 ** (1.0 / p["public_finance.rate_half_life"])
        premium, shut = p["public_finance.risk_premium"], st["market_exclusion"] > 0
        returning = (st["market_reentry"] > 0) & ~shut
        if np.isnan(st["share_65_start"]).any():
            st["share_65_start"] = np.where(np.isnan(st["share_65_start"]), st["share_65_plus"], st["share_65_start"])
        # ageing: pensions, health and care cost more as the share of the old rises; less where systems cover fewer
        cover = np.clip((st["gdp_pc"] / 40000.0) ** 0.5, 0.15, 1.0)
        ageing = p["public_finance.ageing_cost"] * cover * (st["share_65_plus"] - st["share_65_start"]) * 100.0

        def rates(owed, paid):
            """What new debt costs, and what is paid on the whole debt as it rolls over. Nothing rolls over
            while a country is shut out of capital markets."""
            new = np.minimum(p["public_finance.real_rate"] + premium * np.maximum(owed - st["debt_start"], 0.0), 0.15)
            return new, np.where(shut, paid, new + (paid - new) * fade)

        market, effective = rates(debt, st["real_interest"])
        trend = np.clip(st["gdp_pc_growth_recent"] + st["population_growth"], -0.1, 0.1)
        stabilisers = gamma * (g - trend) * 100  # deficits in bad years, surpluses in good ones: nobody decides them
        # The usual response of governments answers the debt without the programme of a government in the match.
        # Where nobody governs that is the debt itself.
        basis = np.where(governed, st["debt_shadow"], debt)
        _, basis_rate = rates(basis, np.where(governed, st["real_interest_shadow"], st["real_interest"]))
        steady = basis * (basis_rate - trend) / (1.0 + trend)  # the balance that holds that debt where it is
        target = steady + beta / (1.0 - rho) * (basis - st["debt_start"])
        own = np.minimum(rho * st["budget_inherited"] + (1.0 - rho) * target + stabilisers,
                         np.maximum(p["public_finance.surplus_limit"], st["primary_balance_start"]))
        war = p["public_finance.war_spending"] * st["interstate_wars"]
        policy = st["policy_revenue"] - st["policy_spending"] - war
        balance = own + policy - ageing
        # After the last decision (decision 184) the usual response answers the whole budget, as where nobody
        # governs: it moves the whole primary balance towards the same target at the same pace and to the same
        # limit, and what it lacks is taken from the programme the government left, never more than it spends.
        released = (st["governed"] > 0) & (st["released"] > 0)
        whole = np.minimum(rho * (st["primary_balance"] + st["ageing_cost"] + war) + (1.0 - rho) * target + stabilisers,
                           np.maximum(p["public_finance.surplus_limit"], st["primary_balance_start"])) - war - ageing
        trim = np.where(released, np.clip(whole - balance, 0.0, np.maximum(st["policy_spending"], 0.0)), 0.0)
        balance = balance + trim
        # shut out of capital markets: nothing can be borrowed for the budget, so what it lacks is cut; in the
        # years of return only a limited deficit can be borrowed
        limit = p["public_finance.reentry_deficit"]
        forced = np.where(shut, np.maximum(-balance, 0.0), np.where(returning, np.maximum(-balance - limit, 0.0), 0.0))
        balance = balance + forced
        # the debt without the programme: everything above except what the government in the match chose
        bare = own - war - ageing
        shadow = np.clip(basis * (1.0 + basis_rate - g)
                         - np.where(shut, np.maximum(bare, 0.0), np.where(returning, np.maximum(bare, -limit), bare)),
                         0.0, 500.0)
        # Below zero the debt is savings: a public fund that earns the safe rate. Before 3 December 2026 the
        # debt stopped at zero and every surplus after that was lost (the first full test: 6% of GDP a year for
        # 25 years). The floor is three years of income, about what the largest funds of today hold.
        debt = np.clip(debt * (1.0 + effective - g) - balance, SAVINGS_FLOOR, 500.0)

        # debt intolerance: poorer countries hit a crisis after a smaller rise
        tolerance = p["public_finance.crisis_margin"] * np.clip((st["gdp_pc"] / 40000.0) ** p["public_finance.tolerance_income"], 0.3, 2.5)
        crisis = st["fiscal_crisis"]
        rise = debt - st["debt_start"]
        hazard = 1.0 - 0.5 ** (1.0 / 10.0)  # as likely as not within a decade, at the margin
        # below the margin the chance falls away fast: at half the margin it is a few in a thousand a year
        p_start = np.where(rise <= tolerance, 2.0 * hazard / (1.0 + np.exp(-(rise - tolerance) / (tolerance * p["public_finance.crisis_onset_width"]))),
                           np.minimum(hazard * rise / tolerance, 0.5))
        # what the engine does not model: debt in foreign currency, commodity prices, sudden stops of lending.
        # They are why poorer countries default at debts a rich country carries; more so the more they owe.
        exposed = np.clip((25000.0 - st["gdp_pc"]) / 20000.0, 0.0, 1.0) * np.clip(debt / 50.0, 0.3, 2.0)
        p_start = np.minimum(p_start + p["public_finance.crisis_base"] * exposed, 0.5)
        u, share = rng.random(len(debt)), rng.random(len(debt))
        start = (crisis <= 0) & (u < p_start)
        written_off = np.clip(p["public_finance.write_off"] + (share - 0.5) * 0.2, 0.05, 0.9)
        for i in np.flatnonzero(start):
            ctx.emit("shock", country=st.countries[i], magnitude=float(debt[i]),
                     data={"kind": "debt_crisis", "debt": round(float(debt[i]), 1),
                           "written_off": round(float(written_off[i]), 2),
                           "shut_out_years": int(round(p["public_finance.exclusion_years"]))})
        debt = np.where(start, debt * (1.0 - written_off), debt)  # restructuring writes off part of the debt
        shadow = np.where(start, shadow * (1.0 - written_off), shadow)
        # tightening nobody chose as a policy costs income while it lasts; loosening gives it back
        tightening = own - st["primary_balance_start"] - stabilisers + forced + trim
        st["fiscal_crisis"] = np.where(start, 3.0, np.maximum(crisis - 1.0, 0.0))
        st["fiscal_crisis_hit"] = (np.where(crisis > 0, p["public_finance.crisis_cost"], 0.0)
                                   + p["public_finance.tightening_cost"] * (tightening - st["consolidation"]))
        ended = (st["market_exclusion"] == 1.0) & ~start   # the last year shut out: the return begins next year
        st["market_reentry"] = np.where(start, 0.0, np.where(ended, np.round(p["public_finance.reentry_years"]),
                                                             np.maximum(st["market_reentry"] - 1.0, 0.0)))
        st["market_exclusion"] = np.where(start, np.round(p["public_finance.exclusion_years"]),
                                          np.maximum(st["market_exclusion"] - 1.0, 0.0))
        st["ageing_cost"] = ageing
        st["consolidation"] = tightening
        st["forced_cut"] = forced
        st["programme_funded"] = np.clip(1.0 - (forced + trim) / np.maximum(st["policy_spending"], 1e-9), 0.0, 1.0)
        st["budget_inherited"] = own
        st["borrowing_rate"] = market
        st["debt"] = debt
        st["debt_shadow"] = np.where(governed, shadow, debt)
        st["extra_debt"] = debt - st["debt_start"]
        st["primary_balance"] = balance
        st["real_interest"] = np.where(start, p["public_finance.real_rate"], effective)  # what is left is restructured
        st["real_interest_shadow"] = np.where(start, p["public_finance.real_rate"], np.where(governed, basis_rate, effective))
        st["fiscal_balance"] = policy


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

    Satisfaction follows income, health and civil liberties, estimated across countries
    in science/estimate/wellbeing.py, plus each country's 2025 gap to that equation. The
    equation is a cross-section: it describes differences between countries at one moment.
    Corruption is not a term. Estimated with it, its coefficient came out positive, so that
    fighting corruption would have lowered satisfaction; the World Happiness Report's own
    table has the opposite sign. The equation is estimated without it since 2 December 2026
    (docs/research/first-match-2026-12.md, section 1). Corruption still counts through what
    it does to income and to how well policies work.
    """
    name = "wellbeing"
    slot = Slot.PUBLIC_OPINION
    reads = frozenset({"gdp_pc", "life_expectancy", "civil_liberties", "schooling",
                       "channel:wellbeing", "civil_war", "interstate_wars", "fiscal_crisis", "market_exclusion"})
    writes = frozenset({"life_satisfaction", "hdi", "satisfaction_residual", "hdi_ratio"})

    def __init__(self, science: Science):
        self.parameters = (*science.prefixed("wellbeing."),
                           design("wellbeing.war_effect", "ladder points", -1.5, -0.6, -0.2,
                                  "Life satisfaction falls sharply in war (Ukraine 2022, Gallup World Poll; "
                                  "general knowledge). Design range.", "Change in life satisfaction during a war"),
                           design("wellbeing.crisis_effect", "ladder points", -1.5, -0.5, -0.2,
                                  "Life satisfaction in a debt crisis falls by more than the loss of income "
                                  "explains. The high end is Greece, where it fell by almost 1.5 points on the 0 "
                                  "to 10 ladder, among the largest falls of any country in those years (the "
                                  "World Happiness Report of 2015, as reported at its release); the other crisis "
                                  "countries of Europe fell far less. The centre was 0.8 until the research "
                                  "session read further (docs/research/answers-2026-12-02.md, 3). The figures "
                                  "were not read from the report's table.",
                                  "Change in life satisfaction while a country is in a debt crisis or shut out "
                                  "of capital markets", grade=Grade.CONTESTED))

    def step(self, ctx):
        st, p = ctx.state, ctx.params
        model = (p["wellbeing.satisfaction_const"]
                 + p["wellbeing.satisfaction_log_income"] * (np.log(st["gdp_pc"]) - 9.5)
                 + p["wellbeing.satisfaction_life_expectancy"] * (st["life_expectancy"] - 72.0)
                 + p["wellbeing.satisfaction_civil_liberties"] * st["civil_liberties"])
        at_war = (st["civil_war"] > 0) | (st["interstate_wars"] > 0)
        resid = st["satisfaction_residual"]
        if np.isnan(resid).any():
            resid = np.where(np.isnan(resid), st["life_satisfaction"] - model - p["wellbeing.war_effect"] * at_war,
                             resid)
            st["satisfaction_residual"] = resid
        in_crisis = (st["fiscal_crisis"] > 0) | (st["market_exclusion"] > 0)
        st["life_satisfaction"] = np.clip(model + resid + st["channel:wellbeing"] + p["wellbeing.war_effect"] * at_war
                                          + p["wellbeing.crisis_effect"] * in_crisis, 0.0, 10.0)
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
