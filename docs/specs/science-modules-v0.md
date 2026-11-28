# Science modules, version 0

Status: approved by the owner (decisions 22 and 23) · Date: 2026-11-28 · Workstream: 1

Code: `science/` (estimation) and `engine/src/world_engine/modules/`. Written ahead of approval at the owner's request, then approved with the merge of pull request #3. Revised on branch `engine/data-integration` with the data the owner supplied: UCDP GED 26.1, Ethnic Power Relations 2021, IMF World Economic Outlook October 2026 and the UN WPP 2024 summary; the changes are marked *(revised)* below.

## Purpose

The first complete world: every country, every year from 2025 to 2125, with each part of the world driven by equations estimated from history or taken from the scientific literature, each number carrying its range, grade and evidence. Version 0 is deliberately simple where data is missing, and says so.

## Inputs and outputs

- **In:** the 2025 starting state (prototype data, V-Dem v16, Our World in Data, UCDP, Ethnic Power Relations, IMF), the parameter library `science-0.2.json` written by `science/estimate/run_all.py`, and the channels from the policy module. Every dataset, with its citation, version and licence, is in `science/sources.json` and `docs/data/sources.md`.
- **Out:** a new world state each year and events: wars starting and ending, debt crises, nuclear strikes, democracies breaking down or forming, warming thresholds, out-of-range warnings, and yearly world indicators.

## How it works

Eleven modules in the fixed yearly order of the architecture spec.

| Module | Method | Main sources |
| --- | --- | --- |
| Demography | Cohort-component projection by single year of age, Brass relational life tables solved to each year's life expectancy, today's ages rebuilt from 1950-2025 history. Fertility follows the historical pace at its level plus the country's own trend; below replacement (2.1) it drifts to a contested long-run level. Migration starts at each country's 2025 gap and fades. | V-Dem external data (UN WPP via Gapminder), UN WPP 2025 population |
| Education | Average schooling rises towards a ceiling, faster where it is low. Design stand-in. | Barro and Lee (2013) |
| Economy | A world frontier growing at a contested pace (1.3% a year, 0.5% to 2.5%; decision 31); each country converges on its own steady state, set by its fundamentals relative to the twenty richest countries, using the conditional convergence regression. The IMF's 2025-2030 outlook sets each country's first years and fades. Growth spells that persist and passing noise, both larger in poorer countries as estimated; world shocks and rare deep recessions. Policy level effects are protected from convergence. *(revised)* | Maddison, V-Dem, 5-year panel 1960-2020; ENV-Growth structure (Dellink et al. 2017); IMF WEO |
| Public finance | Starts from each country's 2025 debt, primary balance and interest rate. Governments move their primary balance towards the balance that holds 2025 debt steady at their interest rate and trend growth, and tighten further as debt rises above 2025 (fiscal reaction estimated within countries); automatic stabilisers follow growth. Interest rates converge to a contested world rate, with a risk premium on extra debt. Policy spending, revenue and war spending add to the balance. Debt crises become likely once debt passes a tolerance that is lower for poorer countries, and write off part of the debt. *(revised)* | IMF WEO October 2026, 1990-2025; Bohn (1998); Mendoza and Ostry (2008); Reinhart, Rogoff and Savastano (2003); Laubach (2009) |
| Distribution | Gini from 2025 plus policy; extreme poverty from lognormal incomes with each country's survey link fitted to 2025. | World Bank PIP |
| Energy | Carbon intensity of income falls at the estimated pace for the country's income; policy moves it. | Global Carbon Budget, Maddison, 1991-2022 |
| Climate | Warming from cumulative CO2 (TCRE) plus other gases; quadratic damages with a contested coefficient. FaIR replaces this next. | IPCC AR6 WG1; Nordhaus; Howard and Sterner (2017) |
| Institutions | Nine V-Dem indices in logit space: a latent level fading towards its 2025 anchor, shocks drawn as whole rows of real yearly changes (heavy tails, co-movement); policy shifts the index while it holds. | V-Dem v16, 1960-2025 |
| Wellbeing | Life satisfaction from income, health, freedom and corruption, plus each country's 2025 gap; war lowers it. HDI by UNDP's formula. | World Happiness Report, UNDP |
| Conflict | Civil war onset and ending by logistic models, with the share of the population excluded from power among the predictors; battle deaths drawn from a power law estimated on war years above 1,000 deaths. Wars between countries only when declared, ending by mutual ceasefire or a yearly chance estimated from the few recent cases; nuclear strikes as design choices with wide ranges. The 2025 start has the civil wars and the one war between states (Russia and Ukraine) that UCDP records as still fighting at the end of 2025. No country loses more than 1% of its people to battle in a year (above every country-year in UCDP 1989-2025; the highest is Eritrea in 1999 at 0.8%). One draw per country and year, so twin worlds share their luck. *(revised)* | V-Dem civil war 1950-1988; UCDP GED 26.1 from 1989; Ethnic Power Relations 2021; Collier and Hoeffler; Fearon and Laitin; Cederman, Wimmer and Min (2010); Richardson (1948); Clauset (2018) |
| Record | World indicators each year; warnings when a country leaves the range the equations were fitted on. | |

**Uncertainty.** Each world draws every parameter from its range; coefficients estimated together are drawn as whole rows of their bootstrap or sampling distribution, so no world combines values that never fitted the data together. Research ensembles use Latin hypercubes and twin worlds, and report which parameters drive each outcome (first-order variance shares, Plischke, Borgonovo and Smith 2013).

## Evidence

Each world draws 199 parameters: 67 from the science library, 106 effects of policy blocks, and 26 design choices or literature values in the modules and the policy module, each with its reason; 15 groups of coefficients are drawn jointly. By grade: 1 strong, 92 moderate, 62 contested, 44 design choice (after the regrading of 2026-11-28). Every study cited in this evidence is listed, with the parameters that rest on it, in `docs/data/literature.md`. The library also keeps the earlier population-growth equation and the pooled growth intercept, which the cohort model and the frontier replaced, for comparison. Methods, results and out-of-sample tests are in `science/reports/validation.md`; the ensemble and a twin-world experiment are in `docs/reports/ensemble-v0.md`.

## Test against reality

- Done: growth beats naive forecasts out of sample (2000-2020); civil war onset AUC 0.86 out of sample (fitted to 1951-2009, tested on 2010-2025), with exclusion from power a clear predictor; governments tighten as debt rises (Bohn's test passes, 0.0145 points of GDP per point of debt each year); life satisfaction cross-validated; poverty reproduces World Bank figures within about 5 points; the rebuilt age structures match UN shares for most countries (they miss migration before 2025, for instance too many over-65s in Italy and the United States); world population in each projected world is compared with UN WPP 2024 for every country (`docs/reports/ensemble-v0.md`).
- Known gaps (corrected 2026-11-28, after the year labels and the benchmark were fixed): world population in 2054 is 9.69 billion in the median world against the UN's 9.81, in 2100 8.65 against 10.18, and it peaks in 2064 against 2084. Two differences pull in opposite directions: world fertility is lower (1.65 against 2.07 in 2054; 1.41 against 1.84 in 2100; also below the Global Burden of Disease forecast of 1.83 in 2050 and 1.59 in 2100) and life expectancy is higher (85.2 against 81.7 in 2100). Migration fades instead of continuing. The pace of fertility decline and of rising life expectancy are to re-estimate on the UN's 1950-2023 series; where to centre is an owner question. No trade links.
- Next (phase 2 gate): the whole world run from 1990 to 2025 against what happened.

## Open questions

Settled: low fertility centred at 1.45 (decision 30); frontier growth 0.5% to 2.5% (decision 31); UCDP, Ethnic Power Relations and IMF data integrated.

1. Data still to supply by hand: UN WPP 2024 single-age population, fertility and mortality; the FaIR v1.6.0 calibration files. (data workstream)
2. Ethnic Power Relations ends in 2021; groups whose position changed since (Syria after 2024) start out of date until a newer release. (data workstream)
