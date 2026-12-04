"""World-state fields the science modules add to the base schema.

Each field has exactly one writer (named in the comment of its group) or none:
fields without a writer are fixed starting facts.
"""
from __future__ import annotations

from ..policy.catalogue import INSTITUTION_INDICES
from ..schema import Field, Level

C, G, L, W, A = Level.COUNTRY, Level.GROUP, Level.LINK, Level.GLOBAL, Level.AGE
NAN = float("nan")

SCIENCE_FIELDS = [
    # V-Dem indices beyond the five in the base schema (written by institutions)
    Field("polyarchy", C, "0-1", "V-Dem electoral democracy index"),
    Field("physical_integrity", C, "0-1", "V-Dem physical violence index: freedom from torture and political killing"),
    Field("free_expression", C, "0-1", "V-Dem freedom of expression and alternative sources of information index"),
    Field("judicial_constraints", C, "0-1", "V-Dem judicial constraints on the executive index"),
    # fixed starting facts (no writer)
    Field("resource_share", C, "share of income", "Resource income as a share of income (V-Dem, latest year)"),
    Field("nuclear_warheads", C, "warheads", "Nuclear weapons held (SIPRI Yearbook 2025, general knowledge)"),
    Field("military_spending_start", C, "share of GDP", "Military expenditure in 2025 (SIPRI)"),
    Field("gini_start", C, "0-1", "Gini index in 2025, before policy"),
    Field("survey_link", C, "share of GDP per person", "Survey income over GDP per person, fitted to 2025 poverty",
          default=NAN),
    Field("homicide_start", C, "per 100,000 per year", "Homicide rate in 2025 (UNODC)"),
    Field("coup_recent_start", C, "0 or 1", "Coup attempt in 2022-2024 (V-Dem)"),
    *[Field(f"anchor:{i}", C, "logit points", f"Long-run level of {i.replace('_', ' ')} in 2025") for i in INSTITUTION_INDICES],
    *[Field(f"latent:{i}", C, "logit points", f"{i.replace('_', ' ')} before policy (written by institutions)")
      for i in INSTITUTION_INDICES],
    # demography
    Field("fertility", C, "children per woman", "Total fertility rate"),
    Field("fertility_path", C, "children per woman", "Fertility without policy"),
    Field("fertility_trend", C, "children per woman per year", "Recent pace of fertility change, fading"),
    Field("life_expectancy_path", C, "years", "Life expectancy without policy"),
    Field("income_peak", C, "dollars (2021 PPP)", "Highest income per person since 2025; life expectancy falls with "
                                                 "income below it", default=NAN),
    Field("age_population", A, "people", "Population by single year of age, 0 to 100 and over"),
    Field("migration_rate", C, "per year", "Net migration as a share of population, from 2025, fading", default=NAN),
    Field("share_under_15", C, "share", "Share of the population under 15"),
    Field("share_65_plus", C, "share", "Share of the population aged 65 and over"),
    Field("birth_rate", C, "per 1,000 per year", "Births per 1,000 people"),
    Field("death_rate", C, "per 1,000 per year", "Deaths per 1,000 people"),
    # education
    Field("schooling_path", C, "years", "Average years of schooling without policy"),
    # economy
    Field("income_2011", C, "2011 international $", "Income per person in Maddison Project units, for the "
          "equations fitted on them"),
    Field("gdp_pc_growth", C, "per year", "Growth of income per person this year"),
    Field("growth_outlook", C, "per year", "IMF projection of growth of income per person, 2025-2030 (NaN: none)",
          default=NAN),
    Field("growth_residual", C, "per year", "Gap between the near-term outlook and the model in 2025, fading",
          default=NAN),
    Field("excluded_share", C, "share of population", "Population in identity groups excluded from power (EPR 2021)"),
    Field("excluded_now", C, "share of population", "Excluded share after policy (written by conflict)"),
    Field("income_shift_applied", C, "log points", "Policy effect on income already passed into income"),
    Field("growth_spell", C, "per year", "Current growth spell: persistent luck in growth"),
    Field("democracy_income", C, "log points", "Income that goes with the country's electoral democracy and has "
                                               "already arrived", default=NAN),
    Field("passing_noise", C, "log points", "Passing deviation of income from its path"),
    Field("climate_damage_applied", C, "log points", "Climate damage already passed into income, against 2025"),
    Field("world_growth_shock", W, "per year", "Worldwide growth shock this year"),
    Field("frontier_income", W, "2021 international $ PPP", "Income per person at the world frontier", default=NAN),
    # public finance
    Field("debt_start", C, "% of GDP", "General government gross debt in 2025 (IMF WEO)"),
    Field("primary_balance_start", C, "% of GDP", "General government primary balance in 2025 (IMF WEO)"),
    Field("real_interest_start", C, "per year", "Interest paid over debt, less inflation, 2025 (IMF WEO)"),
    Field("debt", C, "% of GDP", "General government gross debt"),
    Field("primary_balance", C, "% of GDP", "General government balance before interest"),
    Field("real_interest", C, "per year", "Real interest paid on the whole public debt: it moves to the rate on new "
                                          "debt as the debt is rolled over"),
    Field("real_interest_shadow", C, "per year", "The same for the debt without the programme of the government in "
                                                 "the match"),
    Field("extra_debt", C, "% of GDP", "Debt above its 2025 level"),
    Field("fiscal_balance", C, "% of GDP", "Balance of the policies the government chose, against 2025"),
    Field("fiscal_crisis", C, "years", "Years left of a debt crisis (0 = none)"),
    Field("fiscal_crisis_hit", C, "log points", "Income lost this year to a debt crisis and to budget tightening"),
    Field("governed", C, "0 or 1", "1 where a government in the match decides for this country; 0 where nobody does"),
    Field("released", C, "0 or 1", "1 once the government in the match has made its last decision: the usual "
                                   "response of governments then answers the whole debt, as where nobody governs"),
    Field("budget_inherited", C, "% of GDP", "Primary balance without the programme of the government in the match"),
    Field("debt_shadow", C, "% of GDP", "The debt as it would stand without the programme of the government in the "
                                        "match: what the usual response of governments answers"),
    Field("consolidation", C, "% of GDP", "Budget tightening that no policy chose: the usual response of governments "
                                          "to debt, and cuts forced while nothing can be borrowed"),
    Field("forced_cut", C, "% of GDP", "Cut forced this year because nothing can be borrowed"),
    Field("programme_funded", C, "share", "Share of the government's spending programme that was paid for this "
                                          "year: below 1 while cuts are forced", default=1.0),
    Field("market_exclusion", C, "years", "Years left shut out of capital markets after a default (0 = none)"),
    Field("borrowing_rate", C, "per year", "Real interest asked on new public debt this year, with the risk premium"),
    Field("revenue_start", C, "% of GDP", "General government revenue in 2025"),
    Field("market_reentry", C, "years", "Years left in which only a limited deficit can be borrowed, after the "
                                        "years shut out of capital markets (0 = none)"),
    Field("ageing_cost", C, "% of GDP", "Public spending on pensions, health and care added by ageing since 2025"),
    Field("share_65_start", C, "share", "Share of the population aged 65 and over in 2025", default=float("nan")),
    # energy and climate
    Field("carbon_intensity_path", C, "t CO2 per dollar (2021 PPP)", "Carbon intensity of income without policy"),
    Field("world_co2", W, "Gt CO2 per year", "Fossil CO2 emitted worldwide this year"),
    Field("cumulative_co2", W, "Gt CO2", "CO2 emitted since 1750"),
    Field("warming", W, "C above 1850-1900", "Global warming"),
    Field("climate_damage", W, "log points", "Income lost to warming, against 2025"),
    # wellbeing
    Field("satisfaction_residual", C, "ladder points", "Gap between 2025 life satisfaction and the model", default=NAN),
    Field("hdi_ratio", C, "ratio", "2025 HDI over the engine's HDI formula", default=NAN),
    # conflict
    Field("civil_war", C, "0 or 1", "Civil war under way"),
    Field("war_years", C, "years", "Years the current civil war has lasted"),
    Field("years_since_war", C, "years", "Years since the last civil war ended"),
    Field("war_intensity", C, "deaths per 100,000 per year", "Typical intensity of the current civil war"),
    Field("interstate_war", L, "0 or 1", "War between the two countries"),
    Field("interstate_wars", C, "wars", "Wars with other countries under way"),
    Field("war_damage", C, "log points", "Income destroyed this year by nuclear strikes"),
    Field("nuclear_deaths_share", C, "share of population", "People killed this year by nuclear strikes"),
    # record
    Field("record:democracy", C, "0 or 1", "Polyarchy above 0.5 last year"),
    Field("record:warned", C, "bit flags", "Out-of-range warnings already issued"),
    Field("record:income_start", C, "dollars", "Income per person in 2025 (no writer)"),
    Field("record:income_line", C, "count", "Lines of income growth since 2025 already reported"),
    Field("record:income_peak", C, "dollars", "Highest income per person so far"),
    Field("record:slump_line", C, "count", "Lines of a fall from that peak already reported"),
    Field("record:poverty_start", C, "share of population", "Extreme poverty in 2025 (no writer)"),
    Field("record:poverty_low", C, "share of population", "Lowest extreme poverty so far"),
    Field("record:poverty_flags", C, "bit flags", "1: the halving was reported; 2: a rise from the low was reported"),
]
