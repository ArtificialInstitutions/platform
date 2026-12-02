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

## Changed on 2 December 2026, after the first real match

The research session read the first real match as data (`docs/research/first-match-2026-12.md`) and found four things that shaped its result and that no government chose. The owner's direction on the first: "you don't correct, it crashes, just like in reality" (decision 141). Library `science-0.3`.

**Public finance.**

- *Nothing answers the debt a government's own programme makes.* The usual response of governments to debt (after Bohn 1998) now answers only the debt a country would have had without the programme of the government in the match. A government that changes nothing stays exactly on its usual course; a government that spends without paying is on its own.
- *The usual response stops where real governments have.* It reaches at most 3.5% of GDP before interest (2% to 5%, design choice below the mark of Eichengreen and Panizza (2016): three cases of 5% held for ten years). Before, it grew without limit: 49% of income in the first real match.
- *Tightening costs income.* 0.5% of income for each point of GDP by which a budget is tightened without a policy that names how (0 to 1%, contested), for as long as the tightening lasts.
- *Interest moves as debt rolls over.* New debt costs the world rate plus a premium that grows with debt; the rate on the whole debt moves towards that with the debt's half-life. Before, the premium applied to all debt at once.
- *The chance of a crisis is what its text says and keeps rising.* At the margin a crisis is as likely as not within a decade (it was half that); above it the chance rises in step with debt, up to one in two a year. The margin is now graded a design choice: no study read gives it.
- *A default* writes off 40% of the debt (25% to 55%, each default within 10 points of the world's value), resets interest on what is left, and shuts the country out of capital markets for five years (2 to 9). While it is shut out it cannot run a deficit before interest. What its budget lacks is cut: the cut falls on the government's own spending programme, which buys that much less, and costs income.
- *A crisis is felt.* Life satisfaction is 0.8 ladder points lower (0.3 to 1.5, design choice on one case: Greece, almost 1.5 points) while a country is in a crisis or shut out.

**Institutions.** A country's yearly draw of history now comes from the 150 real changes that started nearest to it in electoral democracy *and in income*. Drawn by level alone, a rich democracy could draw a poor country's coup: Italy drew Suriname's of 1980. When the draw alone moves the index by 0.1 or more in a year, the world says so: an event of kind `democracy_falls` or `democracy_opens`, marked `dealt`, with the country and year of history it came from. A fall gives the government an extra turn.

**Wellbeing.** The life-satisfaction equation is estimated without the corruption term (log income 0.64, life expectancy 0.020 a year, civil liberties 0.51).

**Economy.** Democracy's effect on income is a level, reached at the pace of the study it comes from: 21% in the long run for a democratisation, four fifths of it after 25 years, on both sides of zero (contested). Before, the study's yearly push faded at the engine's slower pace and reached 88%. Only changes of democracy from 2025 on move income, so a larger effect no longer lowers the world's level by itself.

**Smaller corrections** (decision 140): the range of deep world recessions now holds the frequency its text gives; the text on frontier growth says which countries; health spending's effect on years of life and the elections block say what is the project's own number, and the elections block's centre is at the panel's medians.

**Measured** (ten worlds of 72 years, no government; three kinds of government in three countries and three worlds each):

| | Before | Now |
| --- | --- | --- |
| Debt crises per country and year | 0.17% | 0.45% |
| Rich democracies falling below 0.5 in one year | 0.55 per 1,000 country-years | 0 in 40,873 (history: 0 in 1,332) |
| Largest automatic surplus | 54% of income | the limit, or a country's own 2025 surplus |
| The first real match's decisions, played again | -0.28, three defaults | -3.78, six defaults |
| Health spending of 3% of GDP, paid for by taxes (Italy) | | +0.8 to +1.8 |
| The same spending and more, never paid for (Italy) | | -2.0 to -2.8, four to seven defaults |
| A government that changes nothing | level | level, exactly |

**Not done, and open.** Whether 0.45% of country-years in a debt crisis fits history is for the research session to check. The cut forced on a programme is crude: it scales every spending line alike and returns at once when borrowing does. Ageing does not yet weigh on the budget. A world of 72 years takes about 3.3 seconds to compute, up from about 1.6: the draw of history now measures every country against 6,000 real changes each year.


## Changed on 2 December 2026, evening: engine 0.2

The owner asked for the engine's known limits to be worked on before his second test, from what the chats and the tests had found (decision 155). The engine is now `0.2.0`, the record `match-4`, the briefing `briefing-4`. A `match-3` record does not replay.

**Standing rules** (decision 122, first form). A government decides once every four years; in between it now governs through rules. A rule reads one figure of the government's own country, by the name the briefing gives it, and when the figure passes a value the rule sets up to three policies. Up to four rules are in force. A rule acts in the year its condition comes to hold, and again only after the condition has ceased and returned. It reads the figures of the end of last year, all rules on the same figures, so no rule sets off another in the same year. A rule cannot act towards another country. Rules run with no model, are kept in the world's state as numbers, and replay exactly. The gate checks them like policies (`docs/specs/turn-protocol.md`). Not built yet from the second design: rules on anything but one figure and one threshold; agreements between governments.

**Ageing weighs on the budget.** Each point by which the share of people aged 65 and over rises above 2025 adds 0.1% of GDP to public spending in a rich country (range 0 to 0.3, contested), less where income is lower. The value is the cost left after the reforms governments usually make. The finance ministry's table in the briefing shows the line. With the engine's population ageing as fast as it does (decision 73 is still open), the mean country spends 1% of GDP more by 2074, the oldest about 4%.

**The return to capital markets.** After the years shut out, lenders take only a deficit of 3% of GDP before interest for three more years (both design choices, with ranges); what the budget lacks beyond that is cut as before.

**Numbers the research session corrected** (`docs/research/answers-2026-12-02.md`): life satisfaction in a debt crisis falls by 0.5 points, not 0.8 (range 0.2 to 1.5, contested; the high end is Greece); the years shut out are graded contested; the evidence text on where a crisis starts says how the engine's rate compares with history.

**Speed.** The yearly draw of history for democracy finds its 150 nearest real changes through a search tree. A world of 48 years takes 1.3 seconds, down from 1.9.

**Measured** (Italy, three worlds, 48 years, gain in good life-years against the usual course):

| Government | Gain | Defaults |
| --- | --- | --- |
| Changes nothing | 0.00, exactly | 0 to 1 (the usual course's own) |
| Health +3% of GDP, paid by taxes | +0.8 to +1.2 | 0 to 1 |
| Health +3% of GDP, never paid for | -0.5 to -1.0 | 3 |
| The same, with a rule: debt above 160% of GDP raises two taxes | -0.4 to +1.2 | 1 |

A debt crisis starts in 0.3% to 0.6% of country-years in rich countries and 0.7% to 1.0% elsewhere (six worlds, nobody governing), against 1% to 1.7% in the historical record for all countries.

**Not done, and open.**

- Rich countries default more often here than in the record since 1970, where Greece is almost the only case. Italy defaults in the usual course in about half the worlds. The margin at which a crisis becomes likely (60 points of GDP above the 2025 level) is a design choice; for the research session to hold against history by income group.
- An unpaid programme costs less than it did this morning (-0.5 to -1.0 against -2.0 to -2.8), because a crisis lowers life satisfaction less. Whether that is now too mild is a question for the screening, which has to be run again on this engine.
- The forced cut still scales every spending line alike.
- The whole world from 1990 to 2025 against what happened has not been run. It is the next measurement, with the hindcast from 2006 of the second design's step 0.
- Still from the second design: accounts by function with levels, trade and world prices, agreements, figures seen late and with error.

## Changed on 2 December 2026, later in the evening: debt crises by income, ages as measured, the budget in levels

The owner asked for the default problem to be fixed and for the next steps to be started without waiting (decision 156).

**Why rich countries defaulted too often, and what changed.** Four causes were found by tracing countries year by year.

1. *The starting ages were too old where the young had moved in, and too young where they had left.* Today's ages are rebuilt from births and deaths since 1950, which know nothing of migration. Germany started with 29% of people over 65 (measured: 23%), Greece with 26% (24%). Each country's ages are now tilted so that its median age is the one the UN measures for 2025 (`cohort.tilt_to_median`), one number per country.
2. *Greece lost 1% of its people a year to migration that does not exist.* The first year's net migration was the gap between a population growth figure and natural growth. It is now the UN's own projection, the mean of 2026 to 2035. With both corrections the share of people over 65 in 2050 is 35% in Greece (UN medium variant: 34%), 36% in Italy (36%), 37% in Japan (37%), 30% in Germany (30%), 30% in China (31%).
3. *A country at its 2025 debt had a quarter of a percent chance of a crisis every year,* because the chance fell away below the margin over a fixed 15 points of GDP. It now falls away over 12% of the margin.
4. *Income counted too little.* The debt a country can carry before a crisis becomes likely now rises with income to the power 0.8 (was 0.3), between 0.3 and 2.5 times the margin.

The cost of ageing is set lower, 0.05% of GDP per point (range 0 to 0.15): it is what is left after the reforms governments have already legislated, and the afternoon's 0.1 with a range to 0.3 made ageing alone drive Italy and Japan into default.

**Poor countries' crises come from outside the model.** With the changes above, poor countries hardly defaulted at all, which is as wrong as rich ones defaulting often. A yearly chance is added for them, 1% at an income near zero with debt of half of GDP, fading to nothing at 25,000 dollars and growing with debt. It stands for debt in foreign currency, commodity prices and lending that stops. It matches a frequency; it explains nothing, and the text of the number says so.

**Measured** (five worlds of 48 years, nobody governing): a debt crisis starts in 0.14% of country-years in rich countries (was 0.3% to 0.6%), 0.5% in middle-income and 1.1% in poor ones. Italy defaults in two worlds of seven (was about half). In those two its income per person falls by a third over twenty years, a course the engine deals to a rich country about once in a hundred.

**The budget in levels** (the second design's step 1, a first piece). The finance ministry's table now also says what the state takes in (IMF revenue in 2025 plus what the programme raises), what it spends before interest, and what the debt costs, as shares of GDP. The three lines add up to the balance. By function (health, schools, pensions) there are no levels yet: the data for all countries is not in the repository.

**Italy again** (three worlds; gain in good life-years): health paid by taxes +0.8 to +1.2; never paid for -0.3 to -1.8 with three or four defaults; the same with a debt rule -1.1 to +1.2.

**What a government sees** (decision 123, a first piece). A government now sees the first estimate of its income growth, which is wrong by about half a point (a spread of 0.5; a design choice until the sizes of real revisions are measured). The error is the same in the briefing and for a standing rule, and the same when a match is replayed; the true figure stays in the record's series. Other figures are still shown as they are, and none arrives late yet.

**Still open.** Countries with large public assets (Singapore, the Gulf states, Norway) are judged on gross debt. Yearly growth of rich countries swings with a spread of 3.2 points, wider than the record of the advanced economies. Figures that arrive late, and errors measured from real revisions (decision 123); trade between countries, which needs a table of who trades with whom; agreements between governments.

## Changed on 3 December 2026, after the first full test

The owner played a whole match alone on his own machine: Iran, 48 yearly turns, a local model, a constitution he made extreme on purpose (`docs/reports/usual-course-check-2026-12.md` has the part about the world). The main session read the record and replayed the world. What it found in the engine, and what changed (decision 157). The engine is `0.2.1`; a record of `0.2.0` does not replay.

- **A standing rule cut the tax its government had raised.** The model sent the same rule every year. Each time the engine took it for a new rule, forgot that it had acted, and acted again on a condition that had never ceased. Now a rule sent again word for word is the same rule and keeps what it has seen and done; `"standing_rules": null` leaves the rules as they are, like leaving the key out; the match sheet shows every act of a rule in its year, and why a policy was sent back.
- **A carbon price cost the same everywhere.** Its effect on income was one number per dollar a tonne, from studies of European taxes that collect about 1% of GDP. At 250 dollars it collected a tenth of Iran's income for a cost of 1%. The effect is now scaled by the country's CO2 per dollar of income beside the 0.15 kg of the studied economies (scale `carbon_heavy`, 0.2 to 8). The scaling is the engine's assumption and the block says so. Contested.
- **Surpluses were lost.** The debt stopped at zero. Below zero it is now savings, down to three years of income, earning the safe rate. The briefing's budget names them: `public_savings_percent_of_gdp`.
- **Life expectancy rose through a default, two civil wars and the halving of income.** It now falls with income below its earlier peak (`demography.collapse_effect`: 1, 2, 5 years for each log point; contested) and while a civil war lasts (`demography.civil_war_effect`: -1.0, -0.7, -0.3 years; moderate). Both are the project's own estimates on its panel (`science/estimate/life_expectancy_shocks.py`), with three studies cited from memory and entered in the register as unchecked.
- **Every country's usual course is now checked against history** (`engine/scripts/usual_course_check.py`). The engine's swings of income are inside those of 1960 to 2019, on the narrow side.

Looked at and not changed: extreme poverty of 24% at an income of 6,900 dollars follows from Iran's measured poverty and inequality in 2025 once income has more than halved; total repression costs about 2 good life-years of 43 in that world, which is what the cited studies give and is for the research session to judge; a tiny change of policy moved Iran's score by 0.01 or less, so the loss in that match was the government's doing and not luck.
