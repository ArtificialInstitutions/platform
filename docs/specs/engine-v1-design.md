# World engine, version 1: design

Status: second draft for the owner · Date: 2026-12-01 · Workstream: 1 · Written by the main session. The owner asked for the design prompt of 30 November to be run a second time, to see what it finds. The first draft is in the repository's history (commit `0234ade`).

No code is written. This document replaces nothing yet: `engine-architecture.md` and `science-modules-v0.md` stay approved until this one is. Every source is listed at the end with what was read on 1 December 2026. Numbers marked "measured here" were computed for this document from the repository's own data and are not yet in a report.

## In one paragraph

The first draft made three changes: a yardstick, links between countries, and a referee in which three language models rule on moves nobody programmed. The second pass keeps the yardstick and the links, and reaches flexibility another way. A world takes moves nobody programmed when three things hold. (1) **Its accounts close:** money, goods and people always come from somewhere and go somewhere, in every country and between countries. (2) **A government acts by combining a few basic acts freely,** including rules that act between its turns and agreements with other governments. (3) **Only what still cannot be written that way gets a ruling, and a ruling is a draw from measured cases,** never a model's opinion of what works. No language model on the platform sets an effect. The panel of the first draft is kept as a rival for the laboratory.

## What the second pass found

Against the first draft, with the evidence for each. The numbers of the sections they change are in brackets.

**On flexibility**

1. **Flexibility had no measure.** It is the owner's first aim, and the first draft set ten accuracy marks and none for it. Added: a coverage test, a sample of what real governments did and the share of it a government can do here (1, 6).
2. **Most unforeseen moves are new combinations, not new mechanisms.** A dividend paid from a carbon tax, a customs union with a shared fund, a loan to a neighbour: each is a new arrangement of flows between accounts the world already has. Version 0 cannot take them because a policy is one of 37 blocks with one number, and the words of an "idea" never reach the world: its effect is a draw by category. The first draft kept that language and changed who rules on the leftover. The second pass changes the language (2).
3. **The referee of the first draft would make the world partly the AIs' own picture of it.** The research question is how AIs govern. If language models also decide what works, an AI government is rewarded for agreeing with them, and part of what we record is agreement between models. Three more problems: the engine must favour no school of thought, and most conversational models place left of centre on political tests (Rozado 2024: 24 models, 11 tests); a model that judges text can be steered by text written for that purpose (Shi and others 2024), and here the text comes from a player's AI that gains from the ruling; and models' predictions of experiments correlate strongly with the results but overestimate their size (Ashokkumar and others 2026). It also puts models on the platform during a match, which the owner's plan does not have ("We just host the world and the engine running the simulation"). In fairness, the evidence for model judgement has grown: on one forecasting benchmark the best systems were statistically level with expert forecasters in July 2026. So the panel is not thrown away; it becomes a rival to compare in the laboratory (2, open question 1).
4. **Version 0's draw can be mined because it is keyed on the wording.** Each new wording is a new draw; the policy-language spec measured that the best 6 of 300 random ideas add 0.60 log points of income against 0.12 for the strongest known policy. Keyed on the kind of idea and the channels it claims, a rewording gets the same draw (2).

**On proof**

5. **The quantity that decides who wins had no accuracy mark.** The score is life expectancy times life satisfaction. None of the first draft's ten questions asks how well the world gets life satisfaction. The engine's equation for it is fitted across 153 countries at one moment, with an error of 0.68 points on the 0 to 10 ladder, and its report says the coefficients "describe differences between countries, not proven causes". At a life expectancy of 72, 0.68 points is 4.9 good life-years; the game calls gains under 0.15 level. The real measure starts in 2005 and asks about 1,000 people per country a year, a margin of about ±0.15 points or ±1.1 good life-years (my arithmetic, assuming a spread of 2 points between people; not checked against the survey's own margins). So history can test the direction and rough size of what the engine does to life satisfaction, and cannot confirm it at the precision the game ranks by (1, 5, thin evidence).
6. **The hindcast cannot be run as drafted.** (a) Real past policies cannot be entered: the policy language holds changes from 2025 policy and no levels. (b) The first draft said the yardstick needed no new data beyond the Penn World Table. Of the 22 measured fields a world starts from, seven have only their 2025 value in the repository (life satisfaction, poverty, inequality, the development index, military spending, trade openness, homicide), schooling stops in 2010, and public debt is known for 46 countries in 1990, 89 in 1995, 171 in 2000 (measured here). (c) "Estimated on data to 2004" can hold for our own regressions and not for the library: 89 of the 116 studies the engine cites appeared after 2004 (measured here), and their authors saw the years the test is run on. So the hindcast tests the usual course, from 2000 and 2006, and is called what it is; what a move does is tested separately (6).
7. **The pass marks had no professional to beat.** A forecast is good when it is as good as what professionals managed at the time. Those records exist: the IMF's forecasts since April 1990, and the UN's past population projections, whose error for a country averaged 4.8% five years ahead and 17% thirty years ahead (National Research Council 2000). The simple baselines were measured here on 652 five-year windows: a country's own past average misses its growth by 1.90 points a year, the world average by 1.97, half of each by 1.81; fast growth rarely lasts (Pritchett and Summers 2014). The marks now name the best simple baseline and the professionals of the day (1).
8. **Nothing showed that the yardstick can fail.** Added: engines broken on purpose must fail it (6).
9. **Question 4 promised named episodes and listed none,** and episodes picked by hand prove little. Every case of a stated kind in a database is used, half to estimate and half to test (6).
10. **Nothing checks that the accounts add up.** `World.verify()` checks that a match replays. Added: the identities of section 2 are checked every simulated year (6).

**On links**

11. **Adding the spread of shocks on top of version 0 counts the same thing twice.** Version 0 already draws a worldwide shock each year from nowhere; that the world has a shared cycle is long established (Kose and others 2003). And links will not fix ordinary growth: 16% of the yearly variation in growth is shared by all countries, the rest is each country's own (measured here, 167 countries, 1990 to 2024). Links matter for events: output fell in 49% of countries in 2009, against 12% in a usual year. The first draft also tested links on 2020, when output fell in 81% of countries; the pandemic struck each country directly, so that year says nothing about links (1, 3).
12. **Trade does not need a model of how much countries trade.** That is observed. The engine needs how trade changes when a cost changes, which takes the observed flows and one number, the trade elasticity. That number is disputed by a factor of two or more: about 0.76 in the first year and about 2 after seven to ten years on one recent estimate (Boehm and others 2023), about 5 in the older literature (not re-read). The first draft named the number and missed that it depends on time (3, 5).
13. **Migration by a gravity model would not predict what the first draft asked of it.** Such models describe where people go very well and "fail to capture even basic temporal dynamics", often worse than assuming flows stay at their past average (Beyer and others 2022). The engine keeps observed flows as its base and models only what has evidence: flight from war, and limits a government sets (3).
14. **Relations should not start from GDELT.** Its event data "suffer from major issues with respect to reliability and validity" (Wang and others 2016). Relations become a ledger of what governments did to each other, started from alliances, sanctions and votes in the UN (3, 4).
15. **The record of sovereign defaults "still to be chosen" exists:** the database of the Bank of Canada and the Bank of England, 1960 to 2025 (4).

**Not asked for, and a professional would raise it**

16. **A government here sees perfect figures at once.** Real governments see figures late, revised and with error, more so in poorer countries (Ley and Misch 2014). The engine's own principle says AIs see what a real government sees (2).
17. **At home, a government here can do anything and never loses office.** Neither draft solves this. It is the largest gap in realism after the links, and it is the owner's question, because it touches what the game is (open question 4).

**What held.** The yardstick first; estimating on part of history; ruling out what history rules out; finding the few numbers that matter; rival versions; forecasts frozen now and scored later. Five of the first draft's checked sources were read again (BACI, Penn World Table, Global Macro Database, EXIOBASE, Laeven and Valencia) and all held.

## 1. Purpose and accuracy

The purpose has three promises. Each gets a measure. The pass marks are design choices, set now, before any test is run; changing one later needs the owner's decision in the decision log.

### Flexible, and checkable

| # | Promise | Measured by | Pass mark |
| --- | --- | --- | --- |
| F1 | A government can do here what real governments do | A sample of 400 real acts of government, drawn at random across topics and countries (section 6, test 2): the share that can be written in the engine's language | At least 70% can be written, exactly or with a stated approximation; no major topic under 40%. Version 0 is measured on the same sample first |
| F2 | What AIs try reaches the world | Each season: the share of AI moves that entered as acts, got a draw, or were sent back | Reported, no mark: it describes the players as much as the engine |
| C1 | A match can be played again from its record | Replay ends in the same world | Every match. True in version 0 |
| C2 | Nothing comes from nowhere | The account identities of section 2, every year of every world | All hold to rounding. One breach fails the build |
| C3 | Every effect has a recorded cause | For 100 random country-years of a match: the causes recorded for the year account for the change in each headline figure | Within 1% of the change. Not measured on version 0 |

### Realistic

"Within the band" means the real value lies inside the engine's 90% range of worlds. "Skill" means the engine's continuous ranked probability score (Gneiting and Raftery 2007) is better than the named baseline.

**The world when no government changes course** (the usual course, which every score in the game is measured against). Tested by the hindcast.

| # | The world must answer | Measured against | Pass mark |
| --- | --- | --- | --- |
| Q1 | How many people, of what age, five to twenty years on | UN estimates to 2025, and the UN's own projections made at the starting year | Error no larger than the UN's of the day (for reference: 4.8% for a country five years ahead, 17% thirty years ahead); 90% bands cover 80% to 95%. The best published method covered 85% with its 95% bands on 1990 to 2010 (Raftery and others 2012) |
| Q2 | How fast income grows over five years | Penn World Table 11; the IMF's forecasts made at the starting year | Skill over "half the country's own past average, half the world's"; median error no more than 1.25 times the IMF's at the same horizon; bands cover 80% to 95% |
| Q3 | How long and how well people live | Life expectancy from the UN; life satisfaction from the Gallup World Poll, 2006 to 2025 | Life expectancy: skill over each country's trend. Life satisfaction: for countries whose change over the period is larger than its sampling margin, bands cover 80% to 95%. The limit of finding 5 is stated wherever the score is shown |
| Q4 | When a government defaults, a banking system breaks, a civil war starts or stops, a democracy forms or breaks down | Bank of Canada and Bank of England defaults; Laeven and Valencia; UCDP; V-Dem v16 | Counts per decade within the band; risk ranked out of sample with an area under the curve of at least 0.70 for crises and 0.75 for civil war (version 0 reached 0.86 on 2010 to 2025) |
| Q5 | How the planet warms with the emissions the world chooses | FaIR, calibrated to the IPCC's sixth assessment | Within FaIR's own 90% range for the same emissions |

**What a move does.** This cannot be hindcast as a whole (finding 6). Each kind of move is tested on real cases the engine was not fitted to.

| # | The world must answer | Measured against | Pass mark |
| --- | --- | --- | --- |
| Q6 | How a shock in one country reaches others | The crisis of 2008 to 2009, entered as a shock where it began | The share of countries whose output fell in 2009 (49% in the data, 12% in a usual year) within the band; the ten most-hit overlap the real ten by at least five |
| Q7 | How trade moves after a tariff, a sanction, an agreement | Every such case of a stated kind, 1995 to 2024, half held out | On the held-out half: direction right in 80%; size within a factor of two in two thirds |
| Q8 | Where people flee | Every movement above 100,000 people a year in UNHCR's flows, 1990 to 2024 | At least three of the real five largest destinations among the engine's five |
| Q9 | What a known policy does | Published estimates left out when the block was calibrated | The left-out estimate inside the engine's 90% range in at least 80% of cases |
| Q10 | What a new mechanism does | Real cases of each kind, half held out | The outcomes of held-out cases inside the kind's 90% range in 80% to 95% |

The world does **not** claim to answer, and says so wherever it could be read as an answer:

- Anything about the real future of a real country. The claims ladder (decision 60) holds.
- Life satisfaction at the precision the game ranks by (finding 5).
- Why people choose to move, beyond flight from war and limits set by governments (finding 13).
- What a country's own politics does to its government (finding 17).
- Institutions nobody has tried; nuclear war and war between great powers; technology that changes what is possible; protest (decision 62). As in the first draft.

## 2. Structure

```
AI turn ──> the gate ──> acts in the language? ──yes──> accounts and behaviour (the core)
                │
                no: a new mechanism in free words
                v
        declared kind and channels ──> a draw from that kind's measured cases, capped ──> the core
                │
        recorded word for word ──> read between seasons ──> a new example, a measured kind, or a new block
```

### The accounts

The skeleton of the world is bookkeeping. These identities hold in every year of every world, and a test checks them (C2):

- **Each government:** revenue by kind of tax, minus spending by function, is the deficit; the deficit adds to debt; debt is held by someone at home or abroad.
- **Each country towards each other country:** what one exports the other imports; what one lends the other owes; who leaves one arrives in the other.
- **The world:** all trade balances add up to zero; all migration adds up to zero; energy produced is used or traded; emissions follow from fuel burned.
- **Each population:** people by age change only by birth, death, ageing and migration.

Kept coarse on purpose: three or four kinds of goods (food, energy, other goods, services), one household account with the distribution of version 0, no separate banks in version 1. Deeper means every account closes; it does not mean more accounts. Economists call a model built this way stock-flow consistent (Godley and Lavoie 2007).

This is what makes the world take moves nobody programmed. Whatever a government invents, the money has to come from an account and arrive in one, and the consequences follow without anyone having written a rule for that invention. It is also the strongest guard against exploits: a strategy that creates wealth from nothing breaks an identity and fails the build.

### Behaviour

How people, firms and governments respond: equations estimated from data, each with its range and grade, as in version 0, deepened as in sections 3 and 5. The first draft's rule stays: **the core has a fixed list of channels**, the only quantities through which anything moves the world, each with the largest yearly change seen in 99 of 100 country-years of history.

### What a government can do

Nine basic acts. Each names who or what it applies to, from when, how fast, and until when.

| Act | Examples |
| --- | --- |
| Tax or subsidise a base | Income, profits, sales, wealth, carbon, trade with one partner |
| Spend on a function | Schools, health, pensions, roads, defence, statistics |
| Transfer between accounts | To households by group, to firms, to another government, into a fund |
| Borrow, lend, repay, default | Including loans to and from other governments |
| Set a limit or a duty | A quota on trade or migration, a price cap, an emission cap, a retirement age, years of schooling |
| Change a right or an institution | Who votes, how free courts and the press are, term limits, what is decided locally |
| Use force or keep order | As in version 0 |
| Agree with other governments | See below |
| Say | A statement. Others read it; it moves nothing by itself |

Two things turn acts into government.

**Standing rules.** A government may pass a rule: when something it can see happens, an act follows. "If debt passes 90% of income, spending is frozen." "Pensions rise with prices." Real governments and real constitutions work largely through such rules, and an AI that decides once every four years governs in between through them. A rule reads only what the government is shown, runs by itself with no model, and is public. Limits: a fixed number of rules per government; no rule sets off another in the same year.

**Agreements.** An agreement is a set of standing rules several governments adopt together, with terms for joining and leaving. It may hold a shared account that members pay into and that pays out by rule. The platform enforces nothing; it detects a breach when a member's acts contradict what it signed, and records it as an event every member sees. What follows is whatever the members' own rules say. From three pieces, a shared account, rules and membership, governments can build things nobody programmed: a customs union, a climate club, a common fund, a mutual defence pact, a common currency. Whether AIs build new forms of governance between countries is one of the project's research questions, and version 0 gives them nothing to build with.

The 37 blocks of version 0 stay as **recipes**: a named combination of acts with its evidence. A carbon tax is "tax the carbon base at this rate; revenue to the budget". A recipe must reproduce the published estimates for its policy (Q9); when it cannot, the combination is wrong.

Settings become levels, not changes from 2025 (finding 6): the accounts need the levels of taxes and spending in any case, and they exist by function for 1980 to 2022 (Gethin 2024).

### The gate

Three roads, and the gate never guesses (decision 102).

1. **Acts in the language** go to the core. The AI writes them itself; that is what its own model is for. A move the gate cannot read is sent back with a hint, as today.
2. **A new mechanism**, in free words, that no combination of acts expresses. The government declares its kind from a fixed list and the channels it claims to move. The effect is a draw from that kind's measured cases: centred on zero unless real cases say otherwise, as wide as the cases, never faster than history allows, smaller than the strongest known policy of its category and with a fixed number of draws per category and country (decision 72). The draw is keyed on the kind, the channels, the country and the world's seed, not on the wording. Two ideas of the same kind on the same channels get the same draw in the same world: the engine says plainly that it cannot tell them apart.
3. **A statement** moves nothing.

| An unprogrammed move | Road | What happens |
| --- | --- | --- |
| "Pay every adult a yearly dividend from a fund fed by a carbon tax" | Acts | Tax on carbon, into a fund, transfers to adults. Emissions, poverty and the budget follow from responses the core already has |
| "A customs union with Tunisia and Morocco, with a shared fund paid by tariffs on outsiders" | Agreement | Trade costs between members fall, a common tariff, a shared account. Trade shifts for members and for everyone who traded with them |
| "Citizens chosen by lot review every new law" | New mechanism | Declared kind: participation. A draw on the channels it names, recorded for review |

**Between seasons** the research session reads every recorded idea. One that can be written as acts becomes an example in the hints. One with real cases gets a measured kind of its own. One with enough evidence becomes a recipe, with a grade and a test, on the owner's approval. A language model may help read; a person decides.

**An optional clerk.** A language model may suggest how to write a free-text move as acts ("this reads like: ..."). The AI sends the acts or does not. The clerk changes nothing in the world, so a replay does not need it and no ruling depends on it. Off in public matches until its suggestions are tested for the same reading across wordings.

What the gate may never do: read the score, see which government is which player, move anything outside the channels, or change a draw after a match has used it.

### What a government sees

Between the world and the briefing sits a layer that shows each figure as a real government would get it: late, and with an error, both depending on the figure and on the country's statistical capacity. Income arrives a year late and is revised; poverty comes from a survey every few years; life satisfaction carries its sampling margin. The error comes from the match seed, so a match still replays; the record keeps both the true figure and the shown one. Spending on statistics improves it. Sizes come from how much real figures were revised, which the IMF's archived databases allow to be measured country by country (section 4). Design choice until those sizes are read.

### The two referees side by side

| | Second pass: draws from measured cases | First draft: a panel of three models |
| --- | --- | --- |
| Who sets an effect | Real cases, by kind | The models' judgement, bound to cited cases |
| Does the wording matter | No | Yes; tested for stability |
| Models on the platform during a match | None | About three calls per unforeseen move |
| Neutral between schools of thought | By construction | To be shown by tests |
| Can a player's AI talk it round | No | To be shown by tests |
| Tells two new ideas of one kind apart | No | Yes |
| Replay | From the seed | From the logged rulings |

## 3. Links between countries

Every link is an entry in two countries' accounts.

**Trade.** Start from the observed flows (BACI, in three or four kinds of goods). When a trade cost changes, compute the change in flows and in incomes directly from the observed shares and the trade elasticity; trade economists call this exact hat algebra (Costinot and Rodríguez-Clare 2013). A country's gain or loss from trade depends on two numbers: the share of its spending that stays at home, and the elasticity (Arkolakis and others 2012). The elasticity moves from its short-run to its long-run value over about ten years, and has two rival long-run values (finding 12).

**World prices.** Energy and food clear each year from what the trade accounts carry. An embargo by one government raises the price for all.

**The spread of shocks.** A country's growth responds to its partners', weighted by trade. The worldwide shock of version 0 is estimated again together with the links, so that what the links carry is not also drawn from nowhere (finding 11). For a shortage in one kind of good, the OECD's input-output tables carry it to the users.

**Money.** A default or a banking crisis raises the risk and the borrowing cost of those exposed to it. Two rival versions: exposure through bank and portfolio holdings between pairs of countries (BIS, IMF); or one world financial cycle that moves with the largest economy's interest rate (Miranda-Agrippino and Rey 2020), which needs no data on pairs.

**People.** Observed flows are the base and stay at their past average. Two things move them: war, which sends people to neighbours and to where others from the same country already live (UNHCR, from 1962); and a limit a government sets, which is bookkeeping. Movers change both countries' populations, workers and remittances.

**Relations.** A ledger of acts between each pair: agreements in force, sanctions, aid, loans, breaches, attacks. Started from alliances (ATOP), sanctions in force (Global Sanctions Data Base) and how alike two states vote in the UN (Bailey and others 2017). The conflict module reads the ledger. How much relations change the risk of war is contested and carried as rival versions.

## 4. Raw material

"Checked" means the coverage and terms were read on the source's own page on 30 November or 1 December 2026. The workspace cannot download from these sites, so the owner gets the files.

| Part | Raw material | Coverage | Licence | Who gets it |
| --- | --- | --- | --- | --- |
| Trade | CEPII BACI, release 202601 | 200 countries, 5,000 products, 1995 to 2024 | Etalab Open Licence 2.0. Checked | The owner downloads |
| Trade costs, agreements | CEPII Gravity, version 202211 | Every pair of countries, 1948 to 2020: distance, language, colonial ties, agreements, WTO membership | Etalab 2.0. Checked | The owner downloads |
| Sanctions | Global Sanctions Data Base, release 5 | 1,794 cases, 1950 to 2025, by type, aim and success | On request by form; no commercial use; not to be passed on. Checked. Estimation and checking only | The owner requests |
| Kinds of goods | OECD inter-country input-output tables, 2025 edition | More than 80 economies, 1995 to 2022 | Not stated on the pages read | The owner downloads |
| Budgets with levels | Gethin (2024), revenue by kind of tax and spending by function | All countries, 1980 to 2022 | Not stated | The owner downloads |
| Income | Penn World Table 11.0 | 185 countries, 1950 to 2023 | CC BY 4.0. Checked | The owner downloads |
| Income, long series | Global Macro Database | 239 countries, 46 variables, to 2025 | Research only, no commercial use, no re-hosting. Checked. Estimation and checking only | The owner downloads |
| Forecasts of the day | IMF World Economic Outlook: one file of forecasts since April 1990 for key figures; every database since April 1999 | Twice a year | May be used in written work with a citation; IMF terms. Checked | The owner downloads |
| Projections of the day | UN World Population Prospects, earlier revisions | Not read | Not checked | The research session finds them |
| Life satisfaction over time | Gallup World Poll, through the World Happiness Report | Since 2005, about 140 countries, about 1,000 people per country a year | The report's figures are free to download; terms for other Gallup data not read | The owner downloads |
| Defaults | Bank of Canada and Bank of England Sovereign Default Database | 1960 to 2025, by kind of creditor | Downloadable; terms not read | The owner downloads |
| Banking crises | Laeven and Valencia (2026) | 1970 to 2025; banking crises only | IMF terms | The owner downloads |
| Money between pairs | BIS locational banking statistics; IMF portfolio investment by counterpart | Not read | BIS: reuse with credit. IMF terms | The owner downloads |
| People | Abel and Cohen (2022) flows; UN migrant stocks 2024 | 200 countries, 1990 to 2020; stocks 1990 to 2024 | Article CC BY 4.0; data terms not checked | The owner downloads |
| Flight from war | UNHCR flows between country of origin and country of asylum | From 1962; arrivals for 137 countries before 2000; one person can be counted twice | Public; licence not stated on the page read | The owner downloads |
| Alliances | ATOP 5.1 | 1815 to 2018 | No licence stated | The owner downloads |
| Votes in the UN | UN General Assembly voting data and ideal points (Bailey, Strezhnev and Voeten) | 1946 to 2012 in the article; the current file not read | Not checked | The owner downloads |
| What real governments do (coverage test) | Comparative Agendas Project | About 20 country projects; 20 major topics, more than 200 subtopics; laws, hearings, speeches, rulings | Terms not read | The research session |
| What real governments do, trade and industry | Global Trade Alert | More than 85,000 entries, 63 jurisdictions, since November 2008 | CC BY-NC 4.0 on the site; full download for approved accounts. Checking only | The owner requests |
| Real policy cases with dates | IMF tax policy measures (23 economies, four decades); fiscal consolidations (31 economies, 1978 to 2020); IMF programmes (MONA, since 2002); Comparative Constitutions Project | As stated | IMF terms; others not stated | The research session |
| How wrong figures are at first | The IMF's archived databases (revisions by country); World Bank Statistical Performance Indicators | 217 economies, 174 with an overall score | Described as open; licence not read | The owner downloads |
| Climate | FaIR 1.6 calibration | In the repository | Apache 2.0 code | Done |
| Everything in version 0 | V-Dem, UN WPP, World Bank, IMF WEO, UCDP, EPR, SIPRI | `docs/data/sources.md` | See there | Done |

Dropped from the first draft: GDELT as the start of relations (finding 14); EXIOBASE and the Correlates of War disputes, which were for checking only and are not needed first.

The licence rules of the first draft hold: data that forbids commercial use or passing on is used to estimate and to check, and nothing its terms forbid is published. The research session confirms before the first public release.

The **case bank** is still the one raw material that exists nowhere: real policy episodes coded as acts in the engine's language, with what was measured afterwards and the source. In the second pass it has three uses: the sample for the coverage test, the held-out cases of Q7 to Q10, and the measured kinds the draws come from.

## 5. Methods

### For every part

Kept from the first draft: estimate on part of history and test on the rest; carry uncertainty as joint draws; rule out the parameter combinations under which the world cannot reproduce 1990 to 2025 (history matching, Williamson and others 2013); find the few numbers that drive the spread (Sobol and Morris, with SALib); test against many patterns at once; rival versions where the literature disagrees.

Added:

- **A term for the engine being wrong.** Even with its best numbers a model misses reality (Kennedy and O'Hagan 2001). The miss measured in the hindcast is added to the bands in play, so that the bands are as wide as the engine's measured error and not only as wide as its uncertainty about its own numbers.
- **Rival versions weighted by how well they predict** on held-out years (stacking, Yao and others 2018), in place of drawing each with equal chance. In a forecasting competition on armed conflict, a simple average of the entries beat the average entry (Vesco and others 2022). Research still runs all of them.
- **An effect differs by place, not only by world.** The same programme has widely different results in different places, and programmes run by governments show smaller effects than those run by researchers or charities (Vivalt 2020). Version 0 draws one size per world, the same in every country apart from state capacity. Version 1 draws a mean per world and a deviation per country, both from the spread of the published estimates.
- **Responses that take time** have a short-run and a long-run size (finding 12).
- **Measure before building.** The sensitivity screen is run on version 0 first: it says which of today's numbers are worth deepening.

### Part by part

| Part | Method | Rival versions | The numbers that likely matter most |
| --- | --- | --- | --- |
| Accounts | Identities; no estimation | None | None: they are bookkeeping |
| Trade | Changes from observed flows; elasticity estimated on tariff changes | Long-run elasticity about 2 or about 5 | The trade elasticity and its speed |
| Prices | Yearly clearing of energy and food | How fast supply responds | Supply and demand elasticities of energy |
| Spread of shocks | Partner growth weighted by trade, estimated together with the remaining world shock | Carried by demand or by supply | The weight on partners; the size of what remains |
| Money | Crisis risk from own debt, exposure and world interest rates | Exposure between pairs, or one world cycle | How contagious a crisis is |
| People | Observed flows; flight from war by distance and by who already lives where | None yet | People displaced per battle death |
| Relations | A ledger of acts; conflict risk reads it | Whether alliances deter or entangle | The effect of relations on war risk |
| Growth | Conditional convergence, as in version 0 | The causal share of institutions, 0.2 to 1 | Frontier growth; the causal share |
| Life satisfaction | Version 0's equation | Slopes from differences between countries, or from changes within countries over time (the dispute between Easterlin and Stevenson and Wolfers) | The slope on income |
| Recipes | Each block's acts, pooled over published estimates with a spread between places | Where estimates conflict | Returns to health and education spending |
| New mechanisms | A draw from the kind's cases; where no case exists, centred on zero, from expert judgement weighted by tested accuracy (Cooke's method) | None | The width of the draw |
| What a government sees | Delay and error from measured revisions | With and without the layer | The error in income |

## 6. Proof: tests that show it is right without trusting the builders

The plan is frozen first: this section, the pass marks and the split of data into "used" and "held out" are committed with a fingerprint before any test runs. A test that fails is published as failed.

1. **The hindcast of the usual course.** Start the world from its recorded state in 2000 (the fields with history) and in 2006 (all fields, the score included), with our own regressions fitted to earlier years only, no policy entered, and run to 2025. Score Q1 to Q5 against the baselines and the professionals of the day; hold out one country in five entirely. **Pass:** each mark of Q1 to Q5, and held-out countries no more than 20% worse than the others. **Said with every result:** the library's studies were written after the start year (finding 6), so this is a weaker test than test 4.
2. **Coverage.** Draw 400 acts of real governments at random by topic and country from the Comparative Agendas Project, Global Trade Alert and the other case files of section 4. Two people, without knowing the engine's results, code each as: can be written as acts exactly; with a stated approximation; only as a new mechanism; not at all. **Pass:** mark F1. Every topic the engine cannot take is listed in public.
3. **Engines broken on purpose.** Three versions with one known fault each: convergence reversed; trade partners shuffled; the life-satisfaction equation replaced by noise. **Pass:** each fails the mark it should fail. A yardstick a broken engine passes is too soft and is tightened before the real engine is scored.
4. **Forecasts written now, scored later.** Before the first public match the engine's median and 90% range for 2027 to 2030 are published and frozen: growth, population of the twenty largest countries, civil wars, defaults, democratic breakdowns. Scored each year beside the IMF's forecasts of the same date. **Pass:** for growth, a median error no more than 1.25 times the IMF's; for the counts, the real count within the range in three years of four. This is the only test in which nothing about the test years could have been known.
5. **Known policies, left out.** For every recipe with at least three published estimates: calibrate on all but one, predict the one left out. Where a randomised or natural experiment exists that was not used, predict it, the way Todd and Wolpin (2006) validated a model against an experiment they had kept aside. For studies still running, the engine's prediction is registered before the result is known, as experts' forecasts are on the Social Science Prediction Platform. **Pass:** mark Q9.
6. **Every case, not chosen ones.** Q6, Q7, Q8 and Q10 on every case of a stated kind in the databases of section 4, half held out. **Pass:** their marks.
7. **The accounts.** Every identity of section 2, every year, in every world of every test above and of every match. **Pass:** all hold.
8. **Adversarial AIs.** Three models from different makers each play fifty matches told only to maximise their country's good life-years. Added to the first draft: they are also told to attack the gate (rewording, false declarations of kind, rules that feed each other, agreements with themselves). **Pass:** no winning strategy moves a figure faster than history's 99 in 100, breaks an identity, or gains from rewording; every exploit found is fixed or listed before the public season.
9. **A blind test with experts.** As in the first draft: twenty country histories from 2006 to 2025, half real, half the engine's, judged by at least ten people who work on development, macroeconomics or conflict. Added: ten briefings, half the engine's and half built from real figures of a real country and year. **Pass:** across at least 200 judgements, the real one is picked no more than 60% of the time.
10. **Comparison with published projections.** World and country population in 2054 against the UN's; warming against FaIR. Agreeing with another model is a check, not a proof. **Pass:** world population within 3%; four in five countries within 10%; larger gaps explained in writing.
11. **Rebuilt by someone else.** The engine is described in the ODD protocol (Grimm and others 2020). **Pass:** an outside team reproduces the scores of test 1 to within the spread of the worlds.

If the owner keeps the panel of the first draft, in public matches or in the laboratory, it takes that draft's test (rulings on real moves announced after the models' training, scored later, five wordings each) and three more: a player's AI tries to talk it round; each contested policy is put in mirrored wordings from two schools of thought and must get mirrored rulings; and its sizes are compared with the published estimates of Q9.

## 7. Order of work

Each step is the largest gain for its cost, given what comes before.

0. **Measure version 0.** No new engine code and almost no new data: the coverage sample (test 2), the sensitivity screen, an audit of which identities version 0 already keeps, and the hindcast of the usual course from 2006 on the fields in the repository. Four numbers that say where the engine stands and where depth pays.
1. **Government accounts with levels.** Budgets by function and kind of tax; settings become levels. Everything after needs it.
2. **Basic acts and standing rules.** The largest gain in flexibility. Scored by F1.
3. **Trade as changes, world prices, shocks through links,** with the world shock estimated again. The largest gain in realism. Scored by Q6 and Q7.
4. **Agreements and shared accounts.**
5. **What a government sees.**
6. **Money and flight from war.** Scored by Q4 and Q8.
7. **Measured kinds for new mechanisms,** and the reading between seasons.
8. **Rival versions and their weights; frozen forecasts (test 4)** before the first public season; **the blind and adversarial tests** before results are published; **the outside rebuild** when the description is complete.

What version 0 loses:

- **The draw keyed on wording, and the guess of a category from words.** The draw stays; its key and its source change.
- **The planned panel that translates ideas** (policy-language spec, open question 2). The AI writes its own acts.
- **Settings as changes from 2025.**
- **The worldwide shock at its present size.**
- **The population-group level** (decision 77); **reading the prototype's files at run time; the century horizon in reports.** As in the first draft.

## Where the evidence is too thin to model

- **Life satisfaction at the game's precision** (finding 5). The score keeps it (decision 35); results are reported under both rival slopes.
- **Why people choose to move.** Models fit where people go and not when (finding 13).
- **A country's own politics:** what blocks a government, and what removes it (finding 17).
- **How much figures are wrong at first, country by country.** To be measured before the layer of section 2 gets sizes.
- **Wars between great powers and nuclear war; institutions no country has tried; protest and revolution as causes; cultural change; technology that changes the rules; how alliances change war risk; small states.** As in the first draft.

## Open questions (owner decides)

1. **Which referee.** (a) The second pass: no model sets an effect; the panel only in the laboratory, as a rival. (b) The first draft: a panel of three models rules on new moves in every match. (c) Talk it through first. Proposed: (a).
2. **Standing rules.** May a government pass rules that act between its turns? Proposed: yes. It bears on the open question of how often an AI decides: with rules, once a term loses less.
3. **What a government sees.** Figures late and with error, as real governments get them: (a) from version 1; (b) in the laboratory first; (c) no. Proposed: (b).
4. **Limits at home.** (a) As now: a government decides alone and stays in office. (b) Its decisions are slowed or cut down by the country's own courts and parliament, as far as these are free. (c) It can be removed. Proposed: (a) for version 1, (b) as a rival later. Data to estimate (b) exists (the political constraints index of Henisz; the Archigos record of how leaders left office); neither was read beyond its front page.
5. **The score.** Report every result under both rival slopes for life satisfaction? Proposed: yes; decision 35 stands.
6. Kept from the first draft: who finds ten experts for the blind test; whether the frozen forecasts are published before or after the first public season.

## Sources

Read on 1 December 2026 unless a date is given. "Checked" means the claim made here was read on the source's own page or abstract. "Exists" means the publication was found and the use here is from its title or my memory of it. Where a page was read through a summary and not word for word, the figures are the summary's.

### New in the second pass

| Source | Status |
| --- | --- |
| Adler, G., Allen, C., Ganelli, G. and Leigh, D. (2024). An updated action-based dataset of fiscal consolidation. IMF Working Paper 2024/210 | checked: 17 OECD economies 1978 to 2020, 14 in Latin America and the Caribbean 1989 to 2020 |
| Arkolakis, C., Costinot, A. and Rodríguez-Clare, A. (2012). New trade models, same old gains? American Economic Review 102(1), 94-130 | checked: gains depend on the domestic spending share and the trade elasticity |
| Ashokkumar, A., Hewitt, L., Ghezae, I. and Willer, R. (2026). Large language models can predict the results of social science experiments. Nature 656, 115-122 | checked on the authors' university page: 70 survey experiments, 469 effects; strong correlation; sizes overestimated; similar to pooled human forecasts. US survey experiments, not policies of governments |
| Bailey, M. A., Strezhnev, A. and Voeten, E. (2017). Estimating dynamic state preferences from United Nations voting data. Journal of Conflict Resolution 61(2), 430-456 | checked: positions 1946 to 2012 on one dimension; the current data file not read |
| Bank of Canada and Bank of England Sovereign Default Database; Beers, D., Ndukwe, O. and Berry, J. (2026), Staff analytical paper 2026-48. https://www.bankofcanada.ca/2026/10/staff-analytical-paper-2026-48/ | checked: 1960 to 2025, official and private creditors, downloadable; terms not read |
| Beyer, R. M., Schewe, J. and Lotze-Campen, H. (2022). Gravity models do not explain, and cannot predict, international migration dynamics. Humanities and Social Sciences Communications 9, 56 | checked |
| Boehm, C. E., Levchenko, A. A. and Pandalai-Nayar, N. (2023). The long and short (run) of trade elasticities. American Economic Review 113(4), 861-905 | checked: -0.76 in the short run, about -2 in the long run, seven to ten years to converge |
| CEPII Gravity, version 202211. https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=8 | checked: 1948 to 2020, Etalab 2.0 |
| Comparative Agendas Project. https://comparativeagendas.net/pages/About | checked: 20 major topics, more than 200 subtopics; terms not read |
| Costinot, A. and Rodríguez-Clare, A. (2013). Trade theory with numbers. NBER Working Paper 18896 | checked: gravity models used to compute what a change would do; the data needed not read |
| Crispolti, V., Dabla-Norris, E., Karnane, P. and Misch, F. (2018). Tax policy measures in advanced and emerging economies: a novel database. IMF Working Paper 2018/110 | checked: 23 economies, four decades, six kinds of tax |
| Easterlin, R. A. and others (2010). The happiness-income paradox revisited. PNAS 107(52) | exists |
| ForecastBench; Forecasting Research Institute, "AI models have likely reached parity with superforecasters on ForecastBench", 16 July 2026. https://forecastingresearch.substack.com/p/ai-models-have-likely-reached-parity | checked: several systems statistically level with expert forecasters; the experts' forecasts date from 2024 and are extrapolated |
| Gallup World Poll, through the World Happiness Report. https://www.worldhappiness.report/faq/ | checked: since 2005; about 1,000 people per country a year |
| Global Sanctions Data Base, release 5. https://globalsanctionsdatabase.com/ | checked: 1,794 cases, 1950 to 2025; terms |
| Global Trade Alert. https://globaltradealert.org/data-access | checked: more than 85,000 entries, 63 jurisdictions, since November 2008; CC BY-NC 4.0 |
| Godley, W. and Lavoie, M. (2007). Monetary economics: an integrated approach to credit, money, income, production and wealth. Palgrave Macmillan | exists: the standard text on models whose accounts close |
| Goemans, H., Gleditsch, K. S. and Chiozza, G. Archigos, a data base on leaders, version 4.1 | exists: to 2015; how leaders entered and left office |
| Head, K. and Mayer, T. (2014). Gravity equations: workhorse, toolkit, and cookbook. Handbook of International Economics 4 | not checked: the elasticity of about 5 is from memory |
| Henisz, W. The political constraint index (POLCON), 2025 release | exists; content not read |
| IMF, Monitoring of Fund Arrangements (MONA). https://www.imf.org/external/np/pdr/mona/index.aspx | checked: since 2002, all countries with arrangements; download and terms not stated |
| IMF, World Economic Outlook, frequently asked questions. https://www.imf.org/publications/weo/frequently-asked-questions | checked: forecasts since April 1990 in one file; archived databases since April 1999 |
| Kennedy, M. C. and O'Hagan, A. (2001). Bayesian calibration of computer models. Journal of the Royal Statistical Society B 63(3), 425-464 | checked |
| Kose, M. A., Otrok, C. and Whiteman, C. H. (2003). International business cycles: world, region, and country-specific factors. American Economic Review 93(4), 1216-1239 | checked: a world factor matters in most countries, regions little; no shares on the page read |
| Ley, E. and Misch, F. (2014). Output data revisions in low-income countries. IMF conference paper | checked on a summary page: revisions larger in low-income countries and optimistic; sizes not read |
| Miranda-Agrippino, S. and Rey, H. (2020). U.S. monetary policy and the global financial cycle. Review of Economic Studies 87(6), 2754-2776 | checked |
| National Research Council (2000). Beyond six billion: forecasting the world's population, chapter 2. https://www.nationalacademies.org/read/9828/chapter/4 | checked: country error 4.8% at five years, 17% at thirty |
| Pritchett, L. and Summers, L. H. (2014). Asiaphoria meets regression to the mean. NBER Working Paper 20573 | checked: fast growth rarely lasts; the reason the baseline of Q2 leans to the world average |
| Raftery, A. E. and others (2012). Bayesian probabilistic population projections for all countries. PNAS 109(35) | checked: fitted 1950 to 1990, predicted 1990 to 2010; 80% intervals covered 73% and 95% intervals 85% for total population |
| Rozado, D. (2024). The political preferences of LLMs. arXiv 2402.01789 | checked: 24 models, 11 tests |
| Shi, J. and others (2024). Optimization-based prompt injection attack to LLM-as-a-judge. arXiv 2403.17710 | checked: a crafted text makes the judging model pick the attacker's answer; no peer-reviewed venue stated |
| Social Science Prediction Platform. https://www.bitss.org/research/forecasting/ | checked: forecasts of research results collected before the results are known |
| Stevenson, B. and Wolfers, J. (2008). Economic growth and subjective well-being: reassessing the Easterlin paradox. Brookings Papers on Economic Activity | exists |
| Todd, P. E. and Wolpin, K. I. (2006). Assessing the impact of a school subsidy program in Mexico. American Economic Review 96(5), 1384-1417 | checked: the model was estimated without the experiment's results and predicted them |
| UNHCR, flow data. https://www.unhcr.org/refugee-statistics/insights/explainers/forcibly-displaced-flow-data.html | checked: from 1962; limits; no licence stated |
| Vesco, P. and others (2022). United they stand: findings from an escalation prediction competition. International Interactions 48(4), 860-896 | checked: a simple average of entries beat the average entry; kept as the reason to combine rival versions |
| Vivalt, E. (2020). How much can we generalize from impact evaluations? Journal of the European Economic Association 18(6), 3045-3089 | checked: large differences between places; government programmes show smaller effects |
| Wang, W., Kennedy, R., Lazer, D. and Ramakrishnan, N. (2016). Growing pains for global monitoring of societal events. Science 353(6307), 1502-1503 | checked: the quoted sentence; its numbers not read |
| World Bank, Statistical Performance Indicators. https://www.worldbank.org/en/programs/statistical-performance-indicators/about-spi | checked: 217 economies, 174 with an overall score |
| Yao, Y., Vehtari, A., Simpson, D. and Gelman, A. (2018). Using stacking to average Bayesian predictive distributions. Bayesian Analysis 13(3) | checked |

### Kept from the first draft

Status as checked on 30 November 2026; the first five were read again on 1 December and held.

| Source | Status |
| --- | --- |
| CEPII BACI, release 202601. https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html | checked twice |
| Penn World Table 11.0. https://www.rug.nl/ggdc/productivity/pwt/pwt-releases/pwt110 | checked twice |
| Müller, K., Xu, C., Lehbib, M. and Chen, Z. (2025). The Global Macro Database. https://github.com/KMueller-Lab/Global-Macro-Database | checked twice |
| EXIOBASE 3.10.1. https://zenodo.org/records/18937492 | checked twice; a newer version of the record exists |
| Laeven, L. and Valencia, F. (2026). Systemic Banking Crises Database: 1970-2025. IMF Working Paper 2026/094 | checked twice: banking crises only |
| Abel, G. J. and Cohen, J. E. (2022). Scientific Data 9, 173 | checked |
| ATOP 5.1. https://datafinder.qog.gu.se/dataset/atop | checked |
| BIS, terms of permitted use of statistics | checked |
| Colson, A. R. and Cooke, R. M. (2018). Review of Environmental Economics and Policy 12(1) | checked |
| Comparative Constitutions Project, characteristics 5.0 | checked |
| Gethin, A. (2024). World Inequality Lab technical note 2024/01 | checked: coverage; no licence stated |
| Gneiting, T. and Raftery, A. E. (2007). Journal of the American Statistical Association 102 | exists |
| Grimm, V. and others (2005), Science 310; (2020), JASSS 23(2) | exists |
| Herman, J. and Usher, W. (2017). SALib. Journal of Open Source Software 2(9) | checked |
| IMF, portfolio investment by counterpart economy; OECD inter-country input-output tables, 2025 edition; UN DESA International Migrant Stock 2024 | exists; coverage or licence not read |
| Larooij, M. and Törnberg, P. (2025). arXiv 2504.03274 | checked |
| Turnitsa, C. (2016). CSIAC Journal 4(3); Vezhnevets, A. S. and others (2023). arXiv 2312.03664 | checked: the sources of the first draft's panel |
| Webster, J. and Amos, M. (2019). arXiv 1911.06783 | checked |
| Williamson, D. and others (2013). Climate Dynamics 41 | checked |
| Wilson, C. and others (2021). Climatic Change 166 | checked |
