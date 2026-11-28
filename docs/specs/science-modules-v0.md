# Science modules, version 0

Status: approved by the owner (decisions 22 and 23) · Date: 2026-11-28 · Workstream: 1

Code on branch `engine/science-v0`: `science/` (estimation) and `engine/src/world_engine/modules/`. Written ahead of approval at the owner's request, then approved with the merge of pull request #3.

## Purpose

The first complete world: every country, every year from 2025 to 2125, with each part of the world driven by equations estimated from history or taken from the scientific literature, each number carrying its range, grade and evidence. Version 0 is deliberately simple where data is missing, and says so.

## Inputs and outputs

- **In:** the 2025 starting state (prototype data, V-Dem v16, Our World in Data), the parameter library `science-0.2.json` written by `science/estimate/run_all.py`, and the channels from the policy module.
- **Out:** a new world state each year and events: wars starting and ending, debt crises, nuclear strikes, democracies breaking down or forming, warming thresholds, out-of-range warnings, and yearly world indicators.

## How it works

Eleven modules in the fixed yearly order of the architecture spec.

| Module | Method | Main sources |
| --- | --- | --- |
| Demography | Cohort-component projection by single year of age, Brass relational life tables solved to each year's life expectancy, today's ages rebuilt from 1950-2025 history. Fertility follows the historical pace at its level plus the country's own trend; below replacement (2.1) it drifts to a contested long-run level. Migration starts at each country's 2025 gap and fades. | V-Dem external data (UN WPP via Gapminder), UN WPP 2025 population |
| Education | Average schooling rises towards a ceiling, faster where it is low. Design stand-in. | Barro and Lee (2013) |
| Economy | A world frontier growing at a contested pace; each country converges on its own steady state, set by its fundamentals relative to the twenty richest countries, using the conditional convergence regression. Growth spells that persist, passing noise, world shocks and rare deep recessions. Policy level effects are protected from convergence. | Maddison, V-Dem, 5-year panel 1960-2020; ENV-Growth structure (Dellink et al. 2017) |
| Public finance | Debt added by policy since 2025, with interest, a risk premium, war spending and debt crises that restructure part of the debt. | Laubach (2009); Reinhart and Rogoff (2009) |
| Distribution | Gini from 2025 plus policy; extreme poverty from lognormal incomes with each country's survey link fitted to 2025. | World Bank PIP |
| Energy | Carbon intensity of income falls at the estimated pace for the country's income; policy moves it. | Global Carbon Budget, Maddison, 1991-2022 |
| Climate | Warming from cumulative CO2 (TCRE) plus other gases; quadratic damages with a contested coefficient. FaIR replaces this next. | IPCC AR6 WG1; Nordhaus; Howard and Sterner (2017) |
| Institutions | Nine V-Dem indices in logit space: a latent level fading towards its 2025 anchor, shocks drawn as whole rows of real yearly changes (heavy tails, co-movement); policy shifts the index while it holds. | V-Dem v16, 1960-2025 |
| Wellbeing | Life satisfaction from income, health, freedom and corruption, plus each country's 2025 gap; war lowers it. HDI by UNDP's formula. | World Happiness Report, UNDP |
| Conflict | Civil war onset and ending by logistic models; wars between countries only when declared, ending by mutual ceasefire or a yearly chance; nuclear strikes as design choices with wide ranges. One draw per country and year, so twin worlds share their luck. | V-Dem civil war 1950-2006; Collier and Hoeffler; Fearon and Laitin; Hegre et al.; UCDP |
| Record | World indicators each year; warnings when a country leaves the range the equations were fitted on. | |

**Uncertainty.** Each world draws every parameter from its range; coefficients estimated together are drawn as whole rows of their bootstrap or sampling distribution, so no world combines values that never fitted the data together. Research ensembles use Latin hypercubes and twin worlds, and report which parameters drive each outcome (first-order variance shares, Plischke, Borgonovo and Smith 2013).

## Evidence

Each world draws 194 parameters: 61 from the science library, 106 effects of policy blocks, and 27 design choices or literature values in the modules and the policy module, each with its reason; 14 groups of coefficients are drawn jointly. By grade: 1 strong, 94 moderate, 60 contested, 39 design choice. The library also keeps the earlier population-growth equation and the pooled growth intercept, which the cohort model and the frontier replaced, for comparison. Methods, results and out-of-sample tests are in `science/reports/validation.md`; the ensemble and a twin-world experiment are in `docs/reports/ensemble-v0.md`.

## Test against reality

- Done: growth beats naive forecasts out of sample (2000-2020); civil war onset AUC 0.87 out of sample (1986-2006); life satisfaction cross-validated; poverty reproduces World Bank figures within about 5 points; the rebuilt age structures match UN shares for most countries (they miss migration before 2025, for instance too many over-65s in Italy and the United States).
- Known gaps: population falls faster than UN WPP 2024's medium variant, because long-run low fertility is contested and centred below the UN's assumption; life expectancy rises faster than the UN projects; deaths in civil wars use one cross-section; no starting public debt; no trade links.
- Next (phase 2 gate): the whole world run from 1990 to 2025 against what happened.

## Open questions

1. Low fertility: keep the contested range centred at 1.45 children, or centre it on the UN's 1.75? It is the single largest driver of population in 2100. (owner)
2. Frontier growth: the range 0.5% to 2.5% a year covers stagnation to AI-driven acceleration. Keep it this wide? (owner)
3. Data to request or download by hand: UN WPP age data, UCDP after 2006, IMF debt, Ethnic Power Relations, FaIR calibration. (data workstream)
