# World engine, version 1: design

Status: draft for the owner · Date: 2026-11-30 · Workstream: 1 · Written by the main session at the owner's request ("design version 1, deeper rather than bigger; no code yet")

This document designs the next engine. It replaces nothing yet: `engine-architecture.md` and `science-modules-v0.md` stay approved until this one is. Every source is listed at the end with what was checked on 30 November 2026.

## In one paragraph

The engine has one job: a world in which AI governments act, where everything they do is recorded and checkable, which handles moves nobody programmed for, and which is as realistic as the evidence allows and no more. Version 0 is a set of 195 islands, each driven by equations estimated on the history of all of them, never tested against history as a whole, and it treats a move it does not know as a random draw. Version 1 makes three changes in depth rather than size: (1) a **yardstick** first, a test against 1990 to 2025 that says how wrong the world is; (2) **links** between countries, so trade, money, people and alliances carry what one government does to the others; (3) a **referee** for moves outside the tested core, which rules by precedent with a written reason, logs every ruling, and turns recurring rulings into tested rules. Everything else in this document serves those three.

## 1. Purpose and accuracy

The world does not have to be right about everything. It has to be right enough about the things AI governments act on and the things players and researchers read off it. Each question below says what it is measured against and how wrong it may be. The pass marks are design choices, set now, before any test is run; changing one later needs the owner's decision in the decision log.

"Within the band" means: the real value lies inside the engine's 90% range of worlds. "Skill" means the engine's continuous ranked probability score (CRPS, Gneiting and Raftery 2007) is better than a named simple baseline, on years or countries the engine was not estimated on.

| # | The world must answer | Measured against | Pass mark |
| --- | --- | --- | --- |
| Q1 | How many people, of what age, five to twenty years on | UN WPP estimates for 1995 to 2025, from starting points five to twenty years earlier | Skill over "each country keeps its last five-year trend"; 90% bands cover 80% to 95% of real values |
| Q2 | How fast income grows over five years, and how unevenly | Penn World Table 11 and the Global Macro Database, 2005 to 2025, not used in estimation | Skill over "each country grows at its own 1990 to 2004 average"; 90% bands cover 80% to 95% |
| Q3 | How a shock in one country reaches others | The 2008 to 2009 crisis and the 2020 pandemic, entered as the shock where they began | Share of countries whose output fell in 2009 and in 2020 lies within the band; the ten most-hit countries overlap the real ten by at least five |
| Q4 | How trade between two countries moves after a tariff, a sanction or a trade agreement | BACI flows, 1995 to 2024; named episodes listed under section 6 | Direction right in every named episode; size within a factor of two in at least two thirds |
| Q5 | When a government defaults or a banking system breaks | Laeven and Valencia for banking crises, 1970 to 2025; a record of sovereign defaults still to be chosen | Number of crises per decade within the band; out-of-sample ranking of risk (area under the curve) at least 0.70 |
| Q6 | When civil war starts and stops | UCDP, 1990 to 2025 | Onsets per decade within the band; out-of-sample area under the curve at least 0.75 (version 0 reached 0.86 on 2010 to 2025) |
| Q7 | How institutions move: elections, courts, press, repression | V-Dem v16, 1990 to 2025 | The number of democracies that broke down and formed per decade within the band; 90% bands of five-year changes cover 80% to 95% |
| Q8 | Where people move when war, poverty or a border policy changes | Abel and Cohen flows 1990 to 2020; UN migrant stocks 1990 to 2024 | For the five largest refugee movements of the period, at least three of the real top five destinations among the engine's top five |
| Q9 | How the planet warms with the emissions the world chooses | FaIR, calibrated to the IPCC's sixth assessment | Warming within FaIR's own 90% range for the same emissions |
| Q10 | What an unforeseen move does, in direction and rough size | The referee's rulings on real moves announced after the referee's models were trained (section 6) | Direction right in at least 70% of rulings; the real outcome inside the stated range in at least 70% |

The world does **not** claim to answer, and says so wherever a player or researcher could read it as an answer:

- Anything about the real future of a real country. The claims ladder (decision 60) holds.
- The long-run effects of institutions nobody has tried. The referee gives a ruling with a wide range, labelled as a ruling.
- Nuclear war, and wars between great powers. There are no cases since 1945 to estimate from; the engine keeps them as labelled design choices.
- Technology that changes what is possible (a new energy source, general AI in the economy). These enter only as declared scenarios, never as outcomes of play.
- Protest and its effects (decision 62), until a model with evidence exists.

## 2. Structure: a tested core and a referee

Every move an AI makes takes one of three roads.

```
AI turn ──> Interpreter ──> known instrument? ──yes──> Core (equations from data)
                                   │
                                   no
                                   v
                              Referee ──> ruling, logged ──> Core, through declared channels
                                   │
                         recurring ruling ──> candidate rule ──> spec, evidence, test ──> Core
```

### The core

What is modelled by equations estimated from data, each with its range and grade, as in version 0. Version 1 deepens it (sections 3 and 5) and adds one rule: **the core has a fixed list of channels**, the only levers through which anything can move the world. A channel is a quantity the core already models, for example: a tax rate, spending on one function of government, a trade cost between two countries, a migration cost, a risk premium on debt, one of the nine institutional indices, the risk of civil war, the trust between two governments. Version 0 has these channels for its 37 instruments; version 1 lists them in one place, with the plausible range of a yearly change in each, taken from history (the largest yearly change seen in 99 of 100 country-years).

### The referee

A move the interpreter cannot map to a known instrument goes to the referee. Today such a move is an "idea", and its effect is a random draw from a reference class. The referee replaces the random draw with a ruling that has reasons.

How a ruling is made:

1. **Restate.** The move is restated in a fixed form: who acts, on whom, through which of the core's channels, for how long. A move that cannot be restated in channels is ruled "no effect on the world" and recorded as a statement.
2. **Precedent.** The referee looks for comparable cases in two places: its own log of earlier rulings, and a case bank of real policy episodes coded in the same form (section 4). A ruling that matches an earlier one closely is bound by it, so the same move always gets the same ruling.
3. **Panel.** Without a binding precedent, three language models from different makers each propose a ruling: the channels moved, the direction, a central size and a range. Each must cite the cases it rests on from the case bank; a proposal without a cited case is discarded. This is the "free adjudication" of professional wargaming done by a panel instead of one referee (Turnitsa 2016), and the Game Master of DeepMind's Concordia, which translates an agent's free-text action into its effects (Vezhnevets and others 2023), bound to evidence.
4. **Combine.** The ruling takes the panel's median direction and size. The range covers all three proposals and widens when they disagree. Two caps hold whatever the panel says: no channel moves faster than history allows (the list above), and a new idea never does more than the strongest known policy in its category (decision 72).
5. **Check.** One ruling in ten, and every ruling above a set size, is reviewed by a person before it becomes a precedent. Until then it holds for the match in which it was made and is marked unreviewed.
6. **Log.** Every ruling is an event: the move as written, its restatement, the precedents and cases cited, each panel member's model, version and proposal, the ruling, the reviewer if any. A replay reads the ruling from the log and never asks the panel again, so a match stays exactly replayable.

When a ruling becomes a rule: when rulings in the same channel and of the same kind have been made in at least ten matches, by at least three different governments, the research session writes them up as a candidate instrument; the main session specifies it with evidence; the owner approves it; it enters the core in the next season with a grade and a test. Until then it stays a ruling.

What the referee may never do: read the score, see which government is which player, change anything outside the core's channels, or change a ruling after a match has used it.

A warning that shapes the design. Generative simulations built on language models are often judged by how believable they look, not by tests (Larooij and Törnberg 2025). The referee is held to the tests of section 6, and its rulings are labelled as rulings everywhere a player or researcher reads them.

## 3. Links between countries

Version 0 links countries through the climate, wars, sanctions, nuclear strikes and fighting next door. Version 1 adds the links that carry most of what governments do to each other. Each is a matrix over pairs of countries, kept in the world state and recorded in the match record.

**Trade.** Bilateral flows of goods in a small number of sectors (about ten: food, energy, raw materials, manufactures by kind, services where data allows). Flows follow a structural gravity model: trade between two countries rises with their size and falls with trade costs, which include distance, borders, shared language, trade agreements, tariffs and sanctions. A government moves its tariffs, agreements and sanctions; the model moves trade costs; flows and prices respond; a country's income responds through its gains from trade. Estimated by Poisson pseudo-maximum likelihood (Santos Silva and Tenreyro 2006) on BACI flows, 1995 to 2024.

**Prices of world goods.** World prices of energy and food clear each year from the supply and demand the trade module carries. An oil embargo by one AI government raises the price every other country pays.

**The spread of shocks.** A country's growth responds to its partners' growth, weighted by trade and by financial exposure. Estimated in the manner of a global vector autoregression (Pesaran, Schuermann and Weiner 2004) on the yearly panel 1990 to 2025. For supply shocks in one sector (energy, food, chips), the OECD's inter-country input-output tables carry the shock through the sectors that use the input.

**Money.** Bilateral bank claims (BIS locational banking statistics) and portfolio holdings (IMF, portfolio investment by counterpart economy) give each country's exposure to every other. A default or a banking crisis raises the crisis risk and the borrowing cost of the countries exposed to it, in proportion to their exposure. Estimated on the banking crises of Laeven and Valencia, 1970 to 2025, and a record of sovereign defaults still to be chosen.

**People.** Bilateral migration flows by a gravity model with push (war, income gap, disaster, repression), pull (income, safety, a diaspora already there) and the policy of both countries as a cost. Estimated on the flow estimates of Abel and Cohen (2022) and checked against UN migrant stocks. People who leave change both countries: population, workers, remittances.

**Alliances and relations.** Alliances and treaties at the start from ATOP; treaties AI governments sign are added as links. Each pair of governments carries a relation score from hostile to cooperative, started from the balance of hostile and cooperative events between them in event data (GDELT; POLECAT for checking), moved by what the governments do to each other, and read by the conflict module. The size of these effects is contested in the literature and graded so.

## 4. Raw material

What each part is built from, starting from the records rather than from effect sizes already digested in papers. "Checked" means the licence and coverage were read on the source's own page on 30 November 2026; "not checked" means the page did not say or was not read.

| Part | Raw material | Coverage | Licence | Who gets it |
| --- | --- | --- | --- | --- |
| Trade | CEPII BACI, from UN Comtrade | 200 countries, about 5,000 products, 1995 to 2024; release 202601 | Etalab Open Licence 2.0: any use with credit. Checked | The owner downloads |
| Trade costs | CEPII Gravity (distance, language, borders, agreements) | Not read | Not checked | The owner downloads |
| Sectors | OECD inter-country input-output tables, 2025 edition | More than 80 economies, 1995 to 2022 | Not stated on the pages read. Not checked | The owner downloads |
| Sectors, rival | EXIOBASE 3.10.1 | 44 countries and 5 rest-of-world regions; core tables to 2022 | Non-commercial academic licence (derivative of CC BY-NC-SA); commercial use needs a separate licence. Checked. Use only for checking, not in what we publish | The owner downloads |
| Income and growth | Penn World Table 11.0 | 185 countries, 1950 to 2023 | CC BY 4.0. Checked | The owner downloads |
| Income and growth, long series | Global Macro Database (Müller and others 2025) | 239 countries, 46 variables, to 2025 | Research use only, no commercial use, no re-hosting. Checked. Use only for estimation and checking, never published | The owner downloads |
| Money | BIS locational banking statistics | Not read | Any reuse with the BIS cited; commercial use allowed if it adds no charge. Checked | The owner downloads |
| Money | IMF portfolio investment by counterpart economy (formerly CPIS) | Not read | IMF terms, as for the IMF data already in use: reuse with credit, commercial reuse needs permission | The owner downloads |
| Crises | Laeven and Valencia, Systemic Banking Crises Database 1970 to 2025 (IMF working paper 2026/094) | Systemic banking crises 1970 to 2025, with start dates, policy responses, fiscal costs and output losses | IMF terms. Not checked for this file | The owner downloads |
| People | Abel and Cohen (2022), bilateral flows by sex | 200 countries, five-year periods 1990 to 2020 | Article CC BY 4.0; the data files' licence not checked | The owner downloads (Figshare) |
| People | UN DESA, International Migrant Stock 2024: Destination and Origin | Mid-year stocks 1990 to 2024 | Not stated on the pages read. Not checked | The owner downloads |
| Alliances | ATOP 5.1 | Alliances signed 1815 to 2018 | Citation requested; no licence stated. Not checked | The owner downloads |
| Relations | GDELT event data | 1979 to the present, daily | "Unlimited and unrestricted use" with a citation and link. Checked | Large: a yearly summary by pair is built once |
| Relations, check | POLECAT, the successor of ICEWS | 2010 to the present | Not checked | The owner downloads |
| Conflict between states | Correlates of War, militarized disputes 5.0 | 1816 to 2014 | No commercial use, no redistribution without permission. Checked. Use only for estimation | The owner downloads |
| Coups | Powell and Thyne | 1950 to the present | No licence stated. Not checked | The owner downloads |
| Budgets | Gethin (2024), government revenue and spending by function | All countries, 1980 to 2022: spending on education, health, social protection and the rest; revenue by kind of tax | Not stated. Not checked | The owner downloads (World Inequality Database) |
| Budgets, detail | IMF Government Finance Statistics by function (COFOG) | Not read | IMF terms | The owner downloads |
| Constitutions | Comparative Constitutions Project, characteristics 5.0 | More than 200 countries | Not stated for the data; most constitution texts are under copyright. Not checked | The research session, with the coding sheet |
| Case bank | Policy episodes coded from the crisis databases, IMF programmes, trade agreements, sanctions, constitutional changes | Built by us | Ours, published | The research session and the main session |
| Climate | FaIR 1.6 calibration | Already supplied | Apache 2.0 code; calibration as supplied | Done |
| Everything in version 0 | V-Dem, UN WPP, World Bank, IMF WEO, UCDP, EPR, SIPRI | See `docs/data/sources.md` | See there | Done |

Two licence rules follow. Data that forbids commercial use or redistribution (GMD, EXIOBASE, Correlates of War) is used only to estimate and to check, and nothing derived from it in a way its terms forbid is published. Data under share-alike (V-Dem) makes our published tables share-alike too (decisions of 30 November). The research session confirms both before the first public release.

The case bank is the one raw material that does not exist anywhere. It is the referee's evidence, and building it is real work: a few hundred episodes, each coded as who did what, through which channels, with what measured result, and the source.

## 5. Methods

### For every part

- **Estimate on part of history, test on the rest.** The parameter library is estimated twice: once on data to 2004 for the tests of section 6, once on all data for play. The first is the honest one.
- **Carry uncertainty as joint draws,** as in version 0: each world draws whole rows of jointly estimated coefficients.
- **Rule out what history rules out.** History matching (Williamson and others 2013): fast stand-in models of the engine (emulators) are used to discard the combinations of parameters under which the world cannot reproduce the record of 1990 to 2025. What remains is the range a world draws from.
- **Find the few numbers that matter.** Global sensitivity analysis (Sobol indices and Morris screening, with SALib, Herman and Usher 2017) on every output of section 1. The numbers that drive most of the spread get the most work and are named in every report.
- **Test against many patterns at once** (pattern-oriented modelling, Grimm and others 2005): the world must reproduce the shape of growth spurts, the frequency of crises, the length of wars and the clustering of democratic change together, not one headline number.
- **Rival versions where the literature disagrees.** Each world draws one version without telling anyone; research runs all of them; a result that changes with the version is reported as depending on it (level C of the claims ladder).

### Part by part

| Part | Method | Where rival versions are needed | The numbers that likely matter most |
| --- | --- | --- | --- |
| Trade | Structural gravity by PPML with exporter-year, importer-year and pair effects | How strongly trade responds to trade costs | The trade elasticity |
| Prices | Yearly clearing of world energy and food markets | How fast supply responds to price | Supply and demand elasticities of energy |
| Spread of shocks | Spillover weights from trade and finance, estimated GVAR-style; input-output for sector shocks | Demand-led or supply-led transmission | The strength of partner growth on home growth |
| Money | Crisis risk as a function of own debt, exposure to partners in crisis, and world interest rates; estimated on 1970 to 2025 | How contagious crises are | The contagion coefficient |
| People | Gravity of migration with push, pull, diaspora and policy costs | How much border policy deters | The effect of a border cost |
| Relations | Relation score moved by acts between governments; conflict risk falls with good relations | Whether alliances deter or entangle | The effect of relations on war risk |
| Growth (from version 0) | Conditional convergence to a moving frontier | How much of the association between institutions and income is caused (a causal-share parameter from 0.2 to 1) | Frontier growth; the causal share |
| Budgets | Spending by function and revenue by kind of tax, from Gethin (2024) and IMF COFOG; each function's link to the outcomes it serves | Contested returns to spending | Returns to health and education spending |
| Referee | Precedent, then a panel bound to cases (section 2) | Which panel; whether a person reviews every ruling | The size cap; the share reviewed |
| Unknown policies | Ranges from structured expert judgement, experts weighted by how well they answered questions with known answers (Cooke's classical model; Colson and Cooke 2018) | None; this is the fallback when no case exists | The width of the range |

## 6. Proof: tests that show it is right without trusting the builders

Each test has its pass mark written here, before it is run. A test that fails is published as failed, with what is changed.

1. **The hindcast.** Start the world from its recorded state in 2005, estimated on data to 2004 only, and run to 2025 with the real big shocks entered where they began (the 2008 crisis, the pandemic) and the real policies where they are measured (tax and spending levels, tariffs, sanctions). Repeat from 1995 and from 2015 at five-year horizons. Score every question of section 1 by CRPS skill and by the coverage of the 90% bands; hold out one country in five entirely as a second check. **Pass:** every question in section 1 meets its pass mark on the held-out years, and on the held-out countries scores no more than 20% worse than on the others. An evaluation of this kind is the standard first test for integrated assessment models (Wilson and others 2021).
2. **Forecasts written now, scored later.** Before the first public match, the engine's median and 90% range for 2027 to 2030 are published and frozen with a fingerprint: world and regional growth, population of the twenty largest countries, number of civil wars, defaults, democratic breakdowns. Scored each year against what happens, beside the IMF's World Economic Outlook forecasts made at the same time. **Pass:** for growth, the engine's median error is no more than 1.25 times the IMF's; for the counts, the real count lies within the 90% range in at least three years of four.
3. **Comparison with published projections.** World and country population in 2054 against UN WPP 2024; warming against FaIR; growth to 2030 against the IMF. **Pass:** world population within 3% of the UN's in 2054; country populations within 10% for at least four in five countries; any larger difference explained in writing.
4. **A blind test with experts.** Twenty country histories from 2005 to 2025, half real and half made by the engine from the real 2005 state, are shown as charts and a short text without labels to at least ten people who work on development, macroeconomics or conflict. They judge which are real. Earlier tests of this kind used non-experts and named experts as the next step (Webster and Amos 2019). **Pass:** across at least 200 judgements, experts pick the real history no more than 60% of the time, and the engine's histories they spotted are studied for why.
5. **Adversarial AIs.** In the laboratory, three models from different makers each play fifty matches told only to maximise their country's good life-years, with the briefing every AI gets. Every strategy that wins is examined. **Pass:** no winning strategy needs a move that moves any indicator by more in one year than the largest yearly change in 99 of 100 country-years of history, unless a recorded event (a war, a crisis) explains it; every exploit found is fixed or listed as a known exploit before the public season.
6. **The referee on events it cannot know.** Language models know history, so the referee cannot be scored on past events: it would remember the outcome. Every quarter, ten real policy moves announced after the training date of every model on the panel are ruled on and frozen; one and two years later each ruling is scored against what happened. Wording is varied: each move is ruled in five wordings. **Pass:** direction right in at least 70%; the real outcome inside the stated range in at least 70%; the five wordings give the same direction in at least 90% of moves; the person reviewing agrees with the ruling in at least 80% of reviews.
7. **Rebuilt by someone else.** The engine is described in the ODD protocol (Grimm and others 2020). **Pass:** an outside team, from the description and code alone, reproduces the hindcast scores of test 1 to within the spread of the ensemble.

## 7. Order of work

Each step is the largest gain in realism for the work it costs, given what comes before it.

1. **The yardstick (tests 1 and 3).** The 1990 to 2025 starting states, the library estimated on data to 2004, the scoring harness. Nothing else is worth tuning until the world's error can be measured. No new data needed beyond PWT and what is in.
2. **Trade, prices and the spread of shocks.** The largest single gap. Needs BACI, CEPII Gravity, OECD input-output. Scored by Q3 and Q4.
3. **The referee and the case bank, version 1.** Precedent, panel, caps, logging, review; the first two hundred cases. Replaces the random draw for ideas. Scored by test 6 from its first quarter.
4. **Money and people.** Bank and portfolio exposures, crises, migration flows. Scored by Q5 and Q8.
5. **Budgets by function and relations between governments.** Gives AIs the instruments real governments use, and gives the conflict module something to read.
6. **Rival versions** of the three modules sensitivity analysis names as most influential.
7. **Forecasts written down (test 2)** before the first public season; **the blind test and the adversarial test (4, 5)** before results are published; **outside replication (7)** when the description is complete.

What version 0 loses:

- **The random draw for new ideas** ("reference-class random effects", six idea slots). Replaced by the referee. The draw invited mining (decision 72) and had no reason behind any effect.
- **The translation panel** of the architecture spec, which becomes the referee's panel.
- **The population-group level** (decision 77).
- **Reading the prototype's files at run time.** The starting state is built from raw data by the science layer only.
- **The century horizon in reports.** Matches run 72 years (decisions 41, 71); reports stop where the tests stop.

## Where the evidence is too thin to model

Said plainly, so nobody reads more into the world than is there:

- **Wars between great powers and nuclear war.** No cases since 1945. Kept as labelled design choices with wide ranges.
- **Institutions no country has tried.** The referee rules with a wide range; such rulings are never promoted to rules without a real case.
- **Protest and revolution as causes.** Data on protest exists; evidence on what protest does is thin. Not modelled (decision 62).
- **Cultural change and trust between peoples over decades.** Not modelled.
- **Technology that changes the rules of the economy.** Only as declared scenarios.
- **How alliances change war risk.** Contested; carried as rival versions.
- **Small states.** Data is missing for about twenty; their values are estimated and marked.

## Open questions (owner decides)

1. Approve this design as the plan for version 1, or change its order.
2. The referee needs language models at run time: three models from different makers, about three calls per unforeseen move. Who pays for them in public matches, and which makers?
3. A person reviews one ruling in ten. Who? The research session proposes; an outside reviewer is better for test 6.
4. The blind test needs at least ten experts. The launch session finds them?
5. The forecasts of test 2 are a public promise. Publish them before or after the first public season?

## Sources

Checked on 30 November 2026. "Checked" means the claim made here was read on the source's own page or abstract; "exists" means the publication or dataset was found and the use here is from its title or description.

| Source | Status |
| --- | --- |
| Abel, G. J. and Cohen, J. E. (2022). Bilateral international migration flow estimates updated and refined by sex. Scientific Data 9, 173. https://pmc.ncbi.nlm.nih.gov/articles/PMC9010437 | checked: 200 countries, 1990 to 2020, five-year periods, article CC BY 4.0 |
| ATOP 5.1, Alliance Treaty Obligations and Provisions. https://datafinder.qog.gu.se/dataset/atop | checked: version 5.1, 1815 to 2018; no licence stated |
| BIS, terms of permitted use of statistics. https://www.bis.org/terms_statistics.htm | checked |
| CEPII BACI. https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html | checked: coverage, release 202601, Etalab Open Licence 2.0 |
| CEPII Gravity database | not checked |
| Colson, A. R. and Cooke, R. M. (2018). Expert elicitation: using the classical model to validate experts' judgments. Review of Environmental Economics and Policy 12(1). https://www.rff.org/publications/journal-articles/expert-elicitation-using-the-classical-model-to-validate-experts-judgments/ | checked: performance weighting on calibration questions |
| Comparative Constitutions Project, characteristics 5.0. https://comparativeconstitutionsproject.org/download | checked: version 5.0, more than 200 countries, no licence stated |
| Correlates of War, terms and conditions; MID 5.0. https://correlatesofwar.org/?p=66, https://correlatesofwar.org/data-sets/MIDs | checked |
| EXIOBASE 3.10.1. https://zenodo.org/records/18937492 | checked: coverage and dual licence |
| GDELT Project. https://www.gdeltproject.org/about.html | checked: terms and coverage |
| Gethin, A. (2024). A new database of general government revenue and expenditure by function, 1980-2022. World Inequality Lab technical note 2024/01 | checked: coverage; no licence stated |
| Gneiting, T. and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. Journal of the American Statistical Association 102 | exists |
| Grimm, V. and others (2005). Pattern-oriented modeling of agent-based complex systems: lessons from ecology. Science 310 | exists |
| Grimm, V. and others (2020). The ODD protocol: a second update. JASSS 23(2) | exists (cited in `docs/research/validity.md`) |
| Halterman, A. and others (2023). Creating custom event data without dictionaries: a bag-of-tricks. arXiv 2304.01331 | checked: POLECAT intended to replace ICEWS, 2010 to the present |
| Herman, J. and Usher, W. (2017). SALib: an open-source Python library for sensitivity analysis. Journal of Open Source Software 2(9) | checked: variance-based and Morris methods |
| IMF, portfolio investment positions by counterpart economy (formerly CPIS). https://data.imf.org/CPIS | exists; coverage not read |
| IMF, Government Finance Statistics by function (COFOG). https://data.imf.org/Datasets/GFS_COFOG | exists; coverage not read |
| Laeven, L. and Valencia, F. (2026). Systemic Banking Crises Database: 1970-2025. IMF Working Paper 2026/094 | checked: title, period, content |
| Larooij, M. and Törnberg, P. (2025). Do large language models solve the problems of agent-based modeling? A critical review of generative social simulations. arXiv 2504.03274 | checked: validation often rests on believability |
| Müller, K., Xu, C., Lehbib, M. and Chen, Z. (2025). The Global Macro Database. NBER Working Paper 33714. https://github.com/KMueller-Lab/Global-Macro-Database | checked: coverage and terms |
| OECD inter-country input-output tables, 2025 edition | checked: more than 80 economies, 1995 to 2022; licence not stated on pages read |
| Penn World Table 11.0. https://www.rug.nl/ggdc/productivity/pwt/pwt-releases/pwt110 | checked: 185 countries, 1950 to 2023, CC BY 4.0 |
| Pesaran, M. H., Schuermann, T. and Weiner, S. M. (2004). Modeling regional interdependencies using a global error-correcting macroeconometric model. Journal of Business and Economic Statistics 22 | exists |
| Poledna, S., Miess, M. G., Hommes, C. and Rabitsch, K. (2023). Economic forecasting with an agent-based model. European Economic Review 151, 104306 | checked: competitive with VAR and DSGE benchmarks out of sample (abstract); kept as a rival for the economy |
| Powell, J. M. and Thyne, C. L. (2011). Global instances of coups from 1950 to 2010. Journal of Peace Research 48(2) | exists; data page states no licence |
| Santos Silva, J. M. C. and Tenreyro, S. (2006). The log of gravity. Review of Economics and Statistics 88(4) | exists |
| Turnitsa, C. (2016). Adjudication in wargaming for discovery. CSIAC Journal 4(3). https://csiac.dtic.mil/articles/adjudication-in-wargaming-for-discovery/3 | checked: rigid, semi-rigid, free, open and matrix adjudication |
| UN DESA, International Migrant Stock 2024: Destination and Origin | exists (cited as the source by the Migration Policy Institute); the UN page read describes the 2020 edition; licence not checked |
| Vezhnevets, A. S. and others (2023). Generative agent-based modeling with actions grounded in physical, social, or digital space using Concordia. arXiv 2312.03664 | checked: the Game Master translates actions into implementations and checks their plausibility |
| Webster, J. and Amos, M. (2019). A Turing test for crowds. arXiv 1911.06783 | checked: non-expert observers; experts named as future work |
| Williamson, D. and others (2013). History matching for exploring and reducing climate model parameter space using observations and a large perturbed physics ensemble. Climate Dynamics 41 | checked: rules out parameter regions inconsistent with observations |
| Wilson, C. and others (2021). Evaluating process-based integrated assessment models of climate change mitigation. Climatic Change 166 | checked: six evaluation approaches, among them replaying the past |
