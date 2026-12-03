# Which numbers move the score, and do their sources hold?

1 December 2026 · research session · asked for by the owner on 1 December
Plan, written and committed before the run: `research/sensitivity/PLAN.md` · protocol for sources: `source-check.md`
Library: `science-0.2@b2906dddfd10+blocks-0.1@12271f032ee6`

This is also batch 2 of the source check. Register after it: 116 studies, 17 claim checked, 20 exist, 79 unchecked.

## Result

1. **Ten numbers carry half of what moves the gain from a programme of policies, and ten carry 85% of what moves the world's level.** 164 uncertain numbers were screened in 6,760 worlds. The ranking is the same in both halves of the run for eight of the top ten (gain) and nine of ten (level).
2. **None of the ten is copied from a table of a study.** For three the cited study gives a figure the engine can be held against (crisis cost, democracy, frontier growth); for the other seven the study supports the sentence and the number is the project's own. That is what the grades "contested" and "design choice" say; one of the seven (public health spending) is graded "moderate" with no written derivation.
3. **Three of the ten differ from their source in a way that changes results:**
   - A debt crisis costs 18% of income in the engine and it never comes back. The cited study finds 10% after eight years; three other studies find less, and a recovery. This is the number with the largest effect on gain.
   - The benefit of democracy for income is the cited study's after 25 years (19% against 16.9%) but keeps growing to 46% by the end of a match and 88% in the long run, against the study's 21%.
   - The debt level at which a crisis starts cites two papers that are not about when crises start.
4. **Among the numbers with no outside study, one deserves a decision before the ten do.** In the life-satisfaction equation less corruption means *lower* satisfaction. The engine's own text says so and grades it contested. Run through the engine, a successful anti-corruption agency lowers life satisfaction at every point measured, up to forty years on. The World Happiness Report's own table has the opposite sign.
5. **Of the 164 numbers one is graded "strong".** It carries 0.2% of the movement. What moves the score rests on moderate, contested and design-choice numbers, in that order.
6. No retraction was found for any of the ten. One erratum was (Reinhart and Rogoff, 2013).

The items for the main session are numbered at the end. Nothing in the engine was changed.

## The screening

**What was run.** A Morris screening (Morris 1991; Campolongo, Cariboni and Saltelli 2007) with SALib. Every number the library lets vary is a factor: 149 single parameters and 15 groups of coefficients that were estimated together and are moved together. Each factor is stepped between the 5th and 95th percentile of its own range, one at a time, from ten random starting points (ten trajectories, 1,640 steps). Every parameter set is run with two seeds and two worlds of 72 years: nobody acts, and a probe programme in which every country turns up a random quarter of the instruments by at most a quarter of their range. 6,760 worlds in all.

**Two outputs**, in good life-years (life expectancy times life satisfaction / 10), mean over 195 countries and 72 years:

- **Level**: the usual course. It is what every match starts from.
- **Gain**: the probe programme minus the usual course. It is what governments are ranked by (decision 80).

**mu\*** is the mean size of the change in the output for one step of the factor. **Luck** is what the two seeds disagree on for the same step.

**A factor "matters"** if its direction is steady over the ten trajectories or its size is beyond its own luck, with the false discovery rate held at 5% over the 164 factors.

| | Gain | Level |
| --- | --- | --- |
| Matter | 63 | 35 |
| Not told apart from luck at this size of run | 62 | 11 |
| No effect in these worlds | 39 | 118 |
| Share of all movement carried by the top ten | 49% | 85% |

"No effect on level" is by construction for the 108 policy numbers: nobody acts in that world. Of those 108, 51 matter for gain.

### Gain: what a government's result depends on

| Rank | Factor | mu\* | Luck | Grade | Outside study named |
| --- | --- | --- | --- | --- | --- |
| 1 | `public_finance.crisis_cost` | 0.089 | 0.009 | moderate | Furceri and Zdzienicka (2012); Reinhart and Rogoff (2009) |
| 2 | `public_finance.crisis_margin` | 0.080 | 0.015 | contested | Herndon, Ash and Pollin (2014); Reinhart and Rogoff (2010) |
| 3 | `wellbeing.satisfaction` (group) | 0.079 | 0.013 | moderate | none |
| 4 | `policy.basic_income.2` | 0.077 | 0.000 | contested | Kangas et al. (2019) |
| 5 | `policy.health.0` | 0.054 | 0.002 | moderate | Bokhari, Gai and Gottret (2007); Moreno-Serra and Smith (2015) |
| 6 | `economy.democracy_effect` | 0.045 | 0.034 | contested | Acemoglu, Naidu, Restrepo and Robinson (2019) |
| 7 | `policy.weak_state_penalty` | 0.043 | 0.016 | design choice | Olken (2007); Reinikka and Svensson (2004) |
| 8 | `public_finance.reaction` (group) | 0.040 | 0.006 | moderate | Bohn (1998) |
| 9 | `economy.growth` (group) | 0.033 | 0.027 | moderate | none |
| 10 | `policy.elections.0` | 0.030 | 0.018 | design choice | Maerz et al. (2023) |
| 11 | `policy.repression.5` | 0.028 | 0.000 | design choice | none |
| 12 | `policy.cash_transfers.4` | 0.026 | 0.001 | moderate | Haushofer and Shapiro (2016) |
| 13 | `policy.cash_transfers.1` | 0.020 | 0.001 | moderate | Fiszbein and Schady (2009) |
| 14 | `policy.health.1` | 0.018 | 0.000 | contested | Finkelstein et al. (2012) |
| 15 | `policy.labour_rules.2` | 0.017 | 0.000 | contested | Clark (2003); De Witte (1999) |

For scale: the probe programme's gain is 0.03 good life-years on average (5th to 95th percentile of the parameter sets: -0.17 to +0.19), and the same parameters with other seeds move it by 0.06. One step of the first factor moves it by 0.09. **The numbers at the top of this list can each turn the probe's result from a loss into a gain.**

### Level: what the world's course depends on

| Rank | Factor | mu\* | Luck | Grade | Outside study named |
| --- | --- | --- | --- | --- | --- |
| 1 | `economy.frontier_growth` | 0.973 | 0.011 | contested | Gordon (2016) |
| 2 | `wellbeing.satisfaction` (group) | 0.640 | 0.065 | moderate | none |
| 3 | `demography.frontier_gain_share` | 0.430 | 0.004 | contested | Oeppen and Vaupel (2002); Olshansky et al. (2024) |
| 4 | `economy.democracy_effect` | 0.398 | 0.041 | contested | Acemoglu, Naidu, Restrepo and Robinson (2019) |
| 5 | `economy.growth` (group) | 0.234 | 0.030 | moderate | none |
| 6 | `economy.world_shock_tail` | 0.203 | 0.051 | moderate | none |
| 7 | `economy.residual_half_life` | 0.180 | 0.022 | design choice | Hughes (2019) |
| 8 | `wellbeing.war_effect` | 0.127 | 0.016 | design choice | none |
| 9 | `public_finance.crisis_margin` | 0.116 | 0.007 | contested | Herndon, Ash and Pollin (2014); Reinhart and Rogoff (2010) |
| 10 | `economy.world_shock_depth` | 0.115 | 0.025 | moderate | none |
| 11 | `conflict.onset` (group) | 0.090 | 0.022 | moderate | four (see the register) |
| 12 | `conflict.end` (group) | 0.067 | 0.024 | moderate | four (see the register) |
| 13 | `economy.war_cost` | 0.061 | 0.005 | moderate | Collier (1999) |
| 14 | `public_finance.crisis_cost` | 0.047 | 0.005 | moderate | Furceri and Zdzienicka (2012); Reinhart and Rogoff (2009) |
| 15 | `institutions.polyarchy` (group) | 0.039 | 0.030 | moderate | none |

For scale: the level is 51.1 good life-years on average (5th to 95th percentile of the parameter sets: 49.8 to 52.7).

The main session's own ensemble (`docs/reports/ensemble-v0.md`, 48 worlds) found the same first driver, frontier growth, and the same sign for the democracy effect. This screening adds the policy numbers and the ranking below the first three.

The full table of 164 factors is `research/sensitivity/results/factors.csv`; every step is in `steps.csv`.

### By grade

Share of all movement (summed mu\*) by the grade of the factor:

| Grade | Factors | Gain | Level |
| --- | --- | --- | --- |
| strong | 1 | 0.2% | 0.4% |
| moderate | 57 | 45.5% | 40.2% |
| contested | 61 | 41.4% | 49.9% |
| design choice | 44 | 12.7% | 9.4% |

(One group mixes contested and moderate members and is counted apart: 0.2% and 0.1%.) Factors whose evidence names at least one outside study carry 67% of the movement in gain and 60% in level.

### Was the ranking tested?

The plan named four ways the ranking could be wrong. All four were run.

| Test | Result |
| --- | --- |
| Split the ten trajectories in two halves | Top ten in both halves: 8 (gain), 9 (level). Rank correlation among the factors that matter: 0.96 and 0.97 |
| Does one probe programme decide the gain ranking? (each trajectory has its own) | Leaving out any one trajectory keeps 9 or 10 of the top ten. Seven of the top ten are in the top twenty of every single trajectory; the other three in 8 or 9 of 10 |
| Is a ranked factor no larger than a nudge of a thousandth of the scale? | Two of the 63 that matter for gain are (`policy.public_investment.1`, `policy.research.1`): their direction is steady, their size is nothing. None for level. The tenth factor is about 900 times the nudge (gain) and 500 times (level) |
| Does a step change one factor and nothing else? | 492 steps tested (three starting points, every factor): each changed only its own factor's values |

### What the screening does not show

- **It ranks, it does not apportion.** Morris gives the size of one step, not a share of variance, and it says nothing exact about how two numbers work together. Two of the top ten for gain (`weak_state_penalty`, `elections.0`) change sign with the starting point, which is what working together looks like.
- **Ten trajectories.** Ranks below about the fifteenth are not settled. 62 factors could not be told apart from luck for gain; they are not shown to be without effect.
- **The probe is not an AI.** A real government concentrates on a few instruments. The gain ranking is for a programme that touches everything a little. A government that spends 10% of GDP on a basic income would put `basic_income.2` far above everything else.
- **A group's place depends on how it is stepped.** A group moves between whole stored refits ordered along their main direction of joint uncertainty; that is one choice among several.
- **Ranges are taken as given.** A number with a range that is too narrow ranks too low. `world_shock_tail` below is such a case.

## The ten

Chosen by the rule fixed in the plan: down the two lists in turn, gain first, counting only factors whose evidence names an outside study. Three factors were passed over because they name none; they are in the next section.

| | Factor | The engine's number | What the source gives | Read from | Finding |
| --- | --- | --- | --- | --- | --- |
| 1 | `public_finance.crisis_cost` | 3%, **6%**, 10% of income in each of three crisis years | Growth 5.6 points lower in the crisis year; output 10% below trend after eight years | Table 3 col. I, p. 24; p. 13; Figure 1, p. 19 (working-paper version) | **Differs.** The engine's loss is 18% and permanent |
| 2 | `economy.frontier_growth` | 0.5%, **1.3%**, 2.5% a year | Gordon: 0.8% a year per person, 2015 to 2040. Project's panel: United States 0.9% to 1.0% since 2000, the frontier group 1.6% to 2.1% | Gordon's own summary (book not read); `science/data/panel.csv` | Range holds. The text's "1.3% since 2000" is not what the panel gives |
| 3 | `public_finance.crisis_margin` | Debt 30, **60**, 100 points of GDP above 2025 | Nothing: both papers are about growth at levels of debt | p. 573 (Reinhart and Rogoff); Tables 4 and 5, p. 12 (Herndon et al.) | **Not supported.** A design choice with a citation that does not fit |
| 4 | `policy.basic_income.2` | 0, **0.02**, 0.04 ladder points per % of GDP | Better self-reported health, less stress; no life-satisfaction figure | The ministry's two releases (report not openable) | Direction supported. The number is the project's own |
| 5 | `demography.frontier_gain_share` | 0.2, **0.6**, 1.0 of the earlier gain | "Almost 3 months per year" for 160 years; against: yearly gains now below 0.2 years | Opening summary, p. 1029 (Oeppen and Vaupel); Results, on Figure 1 (Olshansky et al.) | Both sides of the dispute exist as cited. No figure for the share in either |
| 6 | `policy.health.0` | 0.2, **0.8**, 1.8 years of life per % of GDP | Elasticity of under-five mortality -0.33, of maternal mortality -0.50 | Abstracts only | Direction supported. The conversion to years is nowhere written down; graded moderate |
| 7 | `economy.democracy_effect` | -0.039, **0**, +0.016 a year per index point | 0.787 (SE 0.226) hundredths of a log point; 16.9% after 25 years, 21.24% in the long run | Table 2 col. 3, p. 61 | **Differs in the long run**: 46% after 72 years, 88% in the end |
| 8 | `policy.weak_state_penalty` | Multiplier 0.5, **1.0**, 1.5 | Schools received 13% of grants (Uganda); audits cut missing spending by 8 points (Indonesia) | Abstracts | Sentence supported. The number is a design choice and says so |
| 9 | `public_finance.reaction` (group) | Response of the budget to debt 0.009, **0.0145**, 0.020 | Own estimate on IMF data, after Bohn's form | Re-run of the project's estimation; Bohn's Table I not reachable | Own estimate reproduced exactly. Bohn's figure not compared |
| 10 | `policy.elections.0` | 1.2, **2.0**, 3.0 logit points | No figure taken from the study. Project's panel: transitions 2.47 at the median, breakdowns 2.34 | The article's record; `science/data/panel.csv` | Range covers history; the centre is below both medians |

Bold marks the engine's central value. Details follow. Every engine or panel figure below is reproduced by `python3 research/sensitivity/checks.py` (output in `research/sensitivity/results/checks.json`).

### 1. Cost of a debt crisis

*Engine.* "Debt crises cost several per cent of output (Reinhart and Rogoff 2009; Furceri and Zdzienicka 2012)." Income is cut by 6% (3% to 10%) in each of the three years of a crisis. Graded moderate.

*Source.* Furceri and Zdzienicka, read in the IMF working-paper version (WP 11/280), not the journal's. A debt crisis lowers growth in the year it starts by 5.566 percentage points (Table 3, column I, p. 24). Eight years on, output is about 10% below trend (p. 13; Figure 1, p. 19). 63 crises, 154 countries, 1970 to 2008. Reinhart and Rogoff's book was not read; no figure in the engine has been traced to a page of it.

*Engine against source.* In the engine, over 168 first crises in six worlds, income against the same world without the cost is: -5.9% after one year, -11.6% after two, -17.0% after three, -18.2% after eight, -18.1% after twelve. The first year matches Table 3. The total is nearly twice the paper's figure for year eight, and nothing comes back. The paper's 10% is what the low end of the engine's range gives (3% a year for three years).

*Against.* Kuvshinov and Zimmermann (2019, European Economic Review 119, 1 to 21) find 2.7% on impact, 3.7% at the peak after five years, then recovery. Borensztein and Panizza (2009) and Levy-Yeyati and Panizza (2011) find the cost short-lived, or gone once the timing is measured by quarter. These three were read from records and summaries, not from their tables.

*Proposed to the main session.* Set the cost so that the eight-year loss is about 10% at the centre, with a range from about 4% (Kuvshinov and Zimmermann's peak) to 18%, and decide whether part of it recovers. Until then the grade is "contested", since four studies disagree on size and on permanence.

### 2. Growth of the frontier

*Engine.* "Income per person at the frontier grew about 2% a year in 1950-2000 and 1.3% since 2000 (United States, Maddison and World Bank); Gordon (2016) expects slower growth, others expect faster growth from automation and AI." 0.5%, 1.3%, 2.5% a year. Graded contested.

*Source.* Gordon's book was not read. His own summary of it (Finance and Development, June 2016) gives 0.80% a year for output per person and 1.20% for output per hour, 2015 to 2040. That supports "expects slower growth" and lies inside the range, below the centre.

*Engine against the project's own panel.* United States: 2.26% a year 1950 to 2000; 0.93% from 2000 to 2019; 0.99% to 2022. So "about 2%" holds and "1.3% since 2000" does not, in this panel. The World Bank series the text also names was not opened; it may be where 1.3 comes from. The engine's frontier is not the United States but the twenty richest countries of more than a million people. Those twenty as they were in 2000 grew 1.57% a year to 2019; the twenty richest of each year, which is how the engine sets its frontier at the start, rose 2.06% a year (1.88% to 2022).

*Against.* The dispute is the evidence: Crafts and Mills put the range of expert views on the growth of total factor productivity from 0.4% (Gordon) to 2% (Brynjolfsson and McAfee). Read from a summary.

*Finding.* The range covers every figure found. The centre (1.3%) sits between the United States alone (0.9% to 1.0%) and the group the engine actually uses (1.6% to 2.1%). The text should say which, with its own figure.

### 3. Where a debt crisis starts

*Engine.* "Rise in debt above the 2025 level, in a rich country, at which a crisis becomes as likely as not within a decade. Where crises start is disputed (Reinhart and Rogoff 2010; Herndon, Ash and Pollin 2014)." 30, 60, 100 points of GDP. Graded contested.

*Sources.* Reinhart and Rogoff (2010), the article's first page (p. 573): median growth is about one point lower when public debt is above 90% of GDP. Herndon, Ash and Pollin (2014), read in the journal's advance version (paged 1 to 23), Tables 4 and 5, p. 12: mean growth above 90% is 2.2%, not Reinhart and Rogoff's -0.1%; 4.2%, 3.1% and 3.2% in the three lower bands; 20 advanced economies, 1946 to 2009.

*Finding.* Both papers are about how fast economies grow at different levels of debt. Neither estimates when a crisis starts. The dispute they stand for is real, but it is a dispute about something else. The number is a design choice.

*Erratum, not retraction.* Reinhart and Rogoff published errata on 5 May 2013 after Herndon, Ash and Pollin found a spreadsheet error and excluded data. The paper stands.

*Proposed.* Say "design choice" in the text and move the two papers to where they fit, or cite a study of debt limits. One candidate turned up in the search: Ghosh et al. (2013, Economic Journal 123, F4 to F30), on how the response to debt weakens when debt is high and, by its title, on the room governments have left. Only its abstract was read.

### 4. Basic income and life satisfaction

*Engine.* "Higher life satisfaction in the Finnish experiment (Kangas et al. 2019). General knowledge, to verify." 0, 0.02, 0.04 ladder points per % of GDP spent. Graded contested.

*Source.* The report exists as cited (Reports and Memorandums of the Ministry of Social Affairs and Health 2019:9, 31 pages). Its text could not be opened. Read instead: the ministry's two releases. 8 February 2019, on this report: 55% of recipients against 46% of the control group in good or very good health; 17% against 25% under high stress; 2,000 unemployed people, 560 euros a month; the survey was answered by 31% of recipients and 20% of the control group; "not yet possible to draw any firm conclusions". No life-satisfaction figure. 6 May 2020, on the final evaluation: recipients "more satisfied with their lives", no figure on the page.

*Finding.* The direction is supported by the later release, not by the report cited. The engine's number is the project's own conversion and is in neither release. Stopped there: the figures are in reports that could not be opened.

*Against.* The largest American trial (Miller et al. 2024, NBER working paper 32711: 1,000 dollars a month for three years) found less stress and better mental health in the first year, gone by the second. Read from the abstract and summaries. The engine's effect arrives in two years and stays.

### 5. Gains in life expectancy above 85

*Engine.* "Above 85 years there is almost no history. Oeppen and Vaupel (2002) find record life expectancy rising steadily; Olshansky et al. (2024) argue gains are slowing. UN WPP 2024 projects slowing gains." Gain above 85 as a share of the gain at 80 to 85: 0.2, 0.6, 1.0. Graded contested.

*Sources.* Oeppen and Vaupel, the article's opening summary (p. 1029): female life expectancy in the record-holding country "has risen for 160 years at a steady pace of almost 3 months per year". Olshansky et al., Results, on Figure 1: in every population studied but Hong Kong and South Korea the yearly rise has slowed to below 0.2 years; the eight longest-lived countries and Hong Kong gained 6.5 years on average from 1990 to 2019.

*Finding.* Both papers say what the engine says they say. Neither gives the share the engine uses; the range from 0.2 to 1.0 is the project's way of spanning the two. The grade fits. The UN projection was not checked.

### 6. Public health spending and years of life

*Engine.* "Public health spending lowers mortality, more in poorer countries and where governance is better (Bokhari, Gai and Gottret 2007; Moreno-Serra and Smith 2015). General knowledge, to verify." 0.2, 0.8, 1.8 years of life expectancy per % of GDP, larger in poorer countries. Graded moderate.

*Sources, abstracts only.* Bokhari et al.: the elasticity of under-five mortality to government health spending is -0.25 to -0.42 (mean -0.33), of maternal mortality -0.42 to -0.52 (mean -0.50). Moreno-Serra and Smith: more publicly funded health spending lowers child and adult mortality, more so for children in poorer countries.

*Finding.* Direction and "more in poorer countries" are supported. "Where governance is better" is in neither abstract. Both papers measure deaths, not years of life; how 0.8 years per % of GDP follows from them is not written anywhere. By decision 74 a number without a written derivation is a design choice. It is graded moderate.

*Against.* Filmer and Pritchett (1999, Social Science and Medicine 49(10), 1309 to 1323) find the effect of public health spending on child mortality small and not distinguishable from zero. The engine's low end, 0.2 years, leaves zero out.

### 7. Democracy and growth

*Engine.* Central 0, low -0.039 (the project's own pooled panel), high +0.016 "per year per index point" (from Acemoglu, Naidu, Restrepo and Robinson). Graded contested.

*Source.* Read in the text: Table 2, column 3, p. 61. Democracy coefficient 0.787 (standard error 0.226) in hundredths of a log point a year; persistence of income 0.963; effect after 25 years 16.9%; long-run effect 21.24%. Democracy there is yes or no, not an index.

*Engine against source.* The +0.016 is the project's conversion (0.787 for a move of about half a point of the index); the paper has no such figure. In the engine a push on growth fades at 1.3% a year, in the paper at 3.7%. So by the growth equation's own arithmetic a half-point rise in the index gives +18.8% after 25 years, like the paper, but +46% after 72 years and +88% in the end, against the paper's 21%.

*One more thing the screening showed.* A higher democracy effect *lowers* the world's level in all ten trajectories. The effect enters as a gap to the twenty richest countries, which are more democratic than most. So a larger benefit of democracy gives the frontier nothing and leaves the other countries further behind. That may be intended; it is worth a sentence in the spec either way.

*Against.* Eberhardt (CEPR discussion paper 13659, 2019; later in the European Economic Review) re-estimates with methods that let countries differ and finds about half the size, near 10%. Read from the abstract.

### 8. Weak states and leakage

*Engine.* "How strongly weak state capacity shrinks effects. Leakage studies range from small to most of the money (Reinikka and Svensson 2004; Olken 2007)." Multiplier 0.5, 1.0, 1.5. Graded design choice.

*Sources, abstracts.* Reinikka and Svensson: in 1991 to 1995 Ugandan schools received on average 13% of the grants meant for them. Olken: audits reduced missing expenditures in Indonesian road projects by about 8 percentage points; the level of missing expenditure was not read.

*Finding.* The sentence is supported at its high end. The number is a design choice and is graded as one. Nothing to hold it against.

### 9. How governments respond to debt

*Engine.* A group of three coefficients estimated together on the IMF's World Economic Outlook database, "fiscal reaction function after Bohn (1998)". The response of the budget balance to debt is 0.0145 (0.009 to 0.020). Graded moderate.

*Check.* Running the project's estimation again (`science/estimate/run_all.py`, in a copy) reproduces the committed library exactly: every estimated parameter, every stored refit, every table. That shows the number follows from the project's panel. It does not show the panel matches the IMF's files; those were not re-downloaded.

*Source.* Bohn's Table I could not be reached: the copy found redirected to an address the fetch tool refused. Batch 1 read the abstract. Stopped there.

*Against.* Ghosh et al. (2013) find "fiscal fatigue": the response weakens at high debt. The engine's response is a straight line in debt. Read from the abstract.

### 10. Elections and the democracy index

*Engine.* "Sized to democratic transitions and breakdowns in V-Dem: moving between closed autocracy (about 0.1) and electoral democracy (about 0.7) is 2-3 logit points; to be estimated from the Episodes of Regime Transformation data (Maerz et al. 2023)." 1.2, 2.0, 3.0 logit points over four years. Graded design choice.

*Source.* The article exists: Journal of Peace Research 61(6), 967 to 984, in print in 2024 (online 2023). It introduces a dataset of 680 episodes, 1900 to 2019. The engine takes no figure from it and says so.

*Engine against the project's own panel.* From 1950, 36 moves of the index from at most 0.2 to at least 0.5 over four years: 2.47 logit points at the median (quartiles 1.81 to 2.70). Ten breakdowns the other way: 2.34 (2.09 to 2.53). The range covers both. The centre, 2.0, is below both medians. The text's own example, 0.1 to 0.7, is 3.04 logit points, not "2-3".

*Finding.* A design choice that says so, and history does not contradict it. The estimate the text promises has not been made.

## Passed over: no outside study, but high in the ranking

By the plan these do not count towards the ten. Each ranks above the tenth chosen factor.

### Life satisfaction (group; second for level, third for gain)

*Engine.* Five coefficients estimated across 153 countries in one year: life satisfaction on income, life expectancy, civil liberties and political corruption. Evidence: "World Happiness Report, World Bank, UN WPP, V-Dem: latest year, measured values only". Graded moderate.

*Check 1: the estimate is reproduced* by running the project's script again.

*Check 2: against the World Happiness Report's own equation* (2022, Table 2.1, read from a summary of the table):

| | Engine | World Happiness Report |
| --- | --- | --- |
| Log income | 0.669 | 0.36 |
| Life expectancy, per year | 0.023 (total) | 0.029 (healthy) |
| Corruption | **+0.327** (V-Dem's index; -0.227 to +0.927) | **-0.704** (perceived; SE 0.271) |

The measures of corruption differ, so the sizes cannot be compared. The signs can. In the engine, more corruption goes with *higher* life satisfaction once the other terms are held fixed; 87% of the stored refits have that sign. The module's own text says so: "The corruption coefficient comes out positive once the other terms are held fixed; it is graded contested and its range spans zero." The library grades it moderate.

*Check 3: what it does in a match.* An anti-corruption agency at full strength, against the same world without it (eight seeds):

| | Corruption | Life satisfaction after 10, 20, 40 years | Income after 40 years |
| --- | --- | --- | --- |
| Egypt | -0.085 | -0.025, -0.020, -0.002 | +2.7% |
| Nigeria | -0.048 | -0.013, -0.008, -0.006 | +2.4% |
| Italy | -0.015 | -0.005, -0.004, -0.002 | +0.4% |

The agency works, and life satisfaction is lower at every point measured, by less as the income it brings builds up. The first figure is what the equation gives by hand: 0.327 times -0.085 is -0.028. In a country with a life expectancy near 72, 0.025 ladder points are about 0.18 good life-years, which is not small beside the gains governments are ranked by. A government that fights corruption is marked down for it through all of its 48 years.

*Also disputed, and not in the evidence text:* whether more income raises satisfaction over time within a country at all (Easterlin et al. 2010 against Stevenson and Wolfers 2008). The engine's 0.669 comes from differences between countries in one year and is applied to change over time.

*Proposed.* Take the corruption term out until there is an estimate over time, or hold its sign at zero or below; state in the evidence that the equation is a cross-section; grade the group contested.

### Growth equation (group; fifth for level, ninth for gain)

Estimated on the project's own panel (Maddison, V-Dem, 1960 to 2020). Reproduced exactly by running the script again. No outside figure to hold it against. Its speed of catching up is what stretches the democracy effect (item 7).

### Chance of a deep world recession (sixth for level)

*Engine.* "Worldwide downturns like 1975, 1982, 2009 and 2020 are rarer and deeper than normal shocks; frequency set by design from those four in 60 years." Probability per year 0.01, 0.03, 0.06. Graded moderate.

*Finding.* Four in sixty years is 0.067 a year. That is above the engine's whole range and more than twice its centre. In the project's panel (146 countries with every year, 1961 to 2022) world income per person grew 2.18% a year on average; the worst years were 2020 (-3.8%), 2009 (-1.1%), 1982 (-0.7%), 1975 (0.0%), 1981 (0.0%). The depth the engine uses (2 to 6 points below a normal year) fits those four. The frequency does not fit its own sentence.

## After engine 0.4 (3 December 2026)

The same screening on today's engine (`0.4.0`, 182 factors). Four trajectories, a number fixed before the run; 728 steps. Files: `research/sensitivity/results-engine-0.4/` (with `comparison.json` against the run after decision 131, which had six trajectories). Four trajectories are few: the top ten of the two halves share eight names for the gain and seven for the level, so the top of the ranking holds and the order inside it does not.

**What a government's decisions add (the gain).** The ten factors that move it most:

1. how much a debt crisis lowers life satisfaction
2. how much income a debt crisis costs
3. how many years a country is shut out of borrowing
4. how much debt is written off
5. the size of world shocks
6. the margin before a crisis
7. growth at the frontier
8. the real interest rate
9. a basic income's effect
10. the birth rate that low-fertility countries return to

Six of the ten are the debt crisis and what follows it. After decision 131 it was two. The reason is plain in the engine's history: the automatic surplus that used to pay every government's debts was capped on 2 December, so a government that spends can now fall into a crisis, and whether it gains or loses depends on how the crisis is written.

- 39 factors matter for the gain (67 before, with more trajectories), 99 cannot be told from luck, 44 have no effect in these worlds.
- 61% of what moves the gain is graded contested, 23% moderate, 16% design choice, none strong.
- Luck by itself (another seed) moves the gain by 0.08 good life-years on average; a change of no importance by 0.0005.

**Where a country ends (the level).** Growth at the frontier, the life-satisfaction equation, world shocks, the gain in life expectancy at the frontier. Six of the top ten are the same as before; the ranking as a whole hardly moved (rank correlation 0.98).

**What follows.**

- The source check now goes first to the debt crisis: Furceri and Zdzienicka (2012), Reinhart and Rogoff (2009), Cruces and Trebesch (2013), and the life-satisfaction cost of a crisis, which has no outside study behind its size.
- This fits `answers-2026-12-03.md`, section 21: the same rise in school spending ends up or down by a good life-year depending on the world. A crisis tipped or not tipped is the likely cause.
- A match is now, to a large degree, a test of whether an AI avoids a debt crisis. That may be what the owner wants. It should be a choice, and the crisis rule should then be the best-evidenced part of the engine. Today it is graded contested.

## For the main session

In order of effect on results. Each is also a line in `docs/backlog.md`.

1. **Crisis cost** (`public_finance.crisis_cost`, first for gain). The engine's loss is 18% and permanent; the cited study has 10% after eight years; three others have less and a recovery. Proposed: centre at about 10% over the crisis, range 4% to 18%, grade contested, and a decision on recovery.
2. **Corruption in the life-satisfaction equation** (second for level, third for gain). Positive sign; an anti-corruption agency lowers life satisfaction for at least forty years. Proposed: take the term out or hold its sign; grade the group contested.
3. **Democracy effect** (fourth for level, sixth for gain). Matches the paper at 25 years, is twice the paper's long-run figure by the end of a match. Proposed: let the push fade at the paper's rate, or cap the long-run effect at the paper's 21%. And say in the spec that a larger effect lowers the world's level.
4. **Crisis margin** (second for gain). The two cited papers are about growth, not about when crises start. Proposed: say design choice; read Ghosh et al. (2013) for a figure.
5. **Chance of a deep world recession** (sixth for level). The range excludes the frequency its own text gives (0.067). Proposed: widen the range to include it, or change the sentence.
6. **Frontier growth** (first for level). "1.3% since 2000" is not what the panel gives for the United States (0.9% to 1.0%) or for the engine's own frontier group (1.6% to 2.1%). Proposed: state which group and its figure. The range can stay.
7. **Two grades under decision 74.** `policy.health.0` (moderate) and the life-satisfaction group (moderate) rest on numbers with no written derivation, or with a sign the module itself calls contested. `policy.basic_income.2` is already contested; its text cites the report for a finding that is in the later evaluation.
8. **Elections.** The text's example is 3.04 logit points, not "2-3"; the centre (2.0) is below the medians of transitions (2.47) and breakdowns (2.34) in the panel. Small.
9. **Bohn (1998), Reinhart and Rogoff (2009), Kangas et al. (2019), Gordon (2016), Hughes (2019)** stay at "exists": their text was not reachable from here. If the owner or anyone has them, five page numbers would close these.

## What would prove this wrong

- **The ranking.** A second run with other trajectories (other starting points, other probe programmes) that changes the top ten. The split-half and leave-one-out tests say this is unlikely for the first eight, possible for places nine and ten. A different probe, for example one that puts all its weight on few instruments, would change the gain ranking by design; so will real governments.
- **The ranges.** The ranking takes every range as the library gives it. If a range is wrong, so is that factor's place.
- **Crisis cost.** The journal version of Furceri and Zdzienicka having different figures from the working paper; or the eight-year figure in the paper being for a different measure than the one read on p. 13.
- **Democracy.** The arithmetic leaves momentum out and assumes the index moves by half a point for a full democratisation. If the engine's convergence speed is meant to be the paper's persistence in another unit, the long-run figures here are wrong; the code says otherwise (`economy.py`, `speed`).
- **Life satisfaction.** A panel estimate over time with the same V-Dem measure that also comes out positive would make the sign a finding and not an artefact of one cross-section.
- **Every "supported" above that rests on an abstract** can be overturned by the tables. They are marked.

## What could not be verified

- **Full text not reachable:** Bohn (1998) Table I; Reinhart and Rogoff (2009), the book; Gordon (2016), the book; Kangas et al. (2019), the report itself; the final evaluation of the Finnish experiment; Hughes (2019); Olken (2007) beyond the abstract. For these the check stopped, as asked.
- **Read from abstracts or summaries only:** Bokhari et al.; Moreno-Serra and Smith; Reinikka and Svensson; all the contradicting studies (Kuvshinov and Zimmermann; Borensztein and Panizza; Levy-Yeyati and Panizza; Filmer and Pritchett; Eberhardt; Ghosh et al.; Miller et al.; Easterlin et al.; Stevenson and Wolfers; Crafts and Mills); the World Happiness Report's Table 2.1.
- **Furceri and Zdzienicka** was read in the working-paper version, **Herndon, Ash and Pollin** in the journal's advance version. Page numbers are theirs.
- **Replication files of the studies** were not opened for any of the ten. What was replicated is the project's own estimation, from the project's own panel.
- **The project's panel against its raw sources** (Maddison, V-Dem, IMF, the World Happiness Report): not re-downloaded; the shell here reaches only GitHub and the package registries.
- **Retractions.** No retraction notice was seen on any page read, and a search on "retraction" and "erratum" for each of the ten found only the Reinhart and Rogoff errata. The Retraction Watch database itself was not queried.
- **No second reader.** One session read every source. The planted-error test that would measure how many errors this reading misses has not been run (`planted-error-test.md`).

## Search log, 1 December 2026

Searches (22), by subject: Furceri and Zdzienicka, debt crises and output · Gordon's growth forecast · Herndon, Ash and Pollin · Kangas, the Finnish basic income report · Olshansky 2024, life expectancy · World Happiness Report, Table 2.1 · Bokhari, Gai and Gottret · Reinikka and Svensson · Oeppen and Vaupel · Hughes, International Futures · Moreno-Serra and Smith · Reinhart and Rogoff 2010 · Reinhart and Rogoff 2009, the book · cost of sovereign default (contradicting studies) · critiques of Acemoglu et al. on democracy and growth · Filmer and Pritchett · the Easterlin paradox · the OpenResearch cash study · Ghosh et al., fiscal fatigue · Reinhart and Rogoff, errata and retraction · critics of Gordon · Maerz et al.

Pages read: Acemoglu et al. (the copy in the University of Chicago's repository) · IMF Working Paper 11/280 · Herndon, Ash and Pollin (advance version) · two releases of the Finnish Ministry of Social Affairs and Health · Olshansky et al. at the publisher · Gordon in Finance and Development. Everything else was read from the records, abstracts and first pages that the searches returned.

Refused by the fetch tool: an address for the IMF paper built by hand; a redirect for Gordon's article in the American Economic Review; a redirect for a copy of Bohn (1998). None was tried again another way.

Not searched: each contradicting study's own critics; working papers after June 2026 beyond what the searches returned; languages other than English.

## Files

| | |
| --- | --- |
| `research/sensitivity/PLAN.md` | The plan, committed before the run |
| `research/sensitivity/morris_run.py` | The run. Ten trajectories take about an hour on two cores |
| `research/sensitivity/morris_report.py` | The ranking, the tests, the choice of the ten |
| `research/sensitivity/checks.py` | The engine and panel figures quoted in this report |
| `research/sensitivity/results/` | `factors.csv`, `steps.csv`, `summary.json`, `checks.json` |
| `science/literature.json` | The register: fifteen entries touched today (batch 2 of the source check) |

The raw output of the run (the two outputs per country for every world, 4.6 MB) is not in the repository; `morris_run.py` reproduces it exactly from the seeds.
