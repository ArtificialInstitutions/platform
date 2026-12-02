# The first real match, read as data; and the main chat's corrections, rechecked

2 December 2026 · research session · asked for by the owner on 2 December
Every figure below comes from a script in `research/first-match/`, `research/sensitivity/` or `research/tables/`; the list is at the end.

## Result

1. **The main chat's two corrections of last night hold.** A debt crisis now costs 10% to 11% of income, as the cited study finds. An anti-corruption agency no longer lowers life satisfaction.
2. **One of the two is half a correction.** The corruption term was switched off but the rest of the equation was left as it was estimated with the term in it. Estimated again without it, civil liberties count a quarter less (0.51 against 0.67).
3. **Italy's result in the first match was shaped by three things the AI did not choose and the match sheet does not show:**
   - In 2027 Italy's democracy index fell from 0.75 to 0.23. The engine drew it. It is the coup of Suriname in 1980, replayed in Italy. The AI was shown the number and no news of it; the record holds no event for it.
   - The engine answered the AI's spending with an automatic budget surplus of its own: 21% of income a year by 2049, 49% by 2065. It costs nobody anything. Without it the match would have ended decades earlier.
   - The briefing showed the AI a budget surplus that grew every term (38% of income in 2066) while the debt went past 300%.
4. **Two engines now carry one name.** The engine of the evening and the corrected engine write the same engine and library name into a record. Played in each, the same decisions give Italy -1.20 and -0.28.
5. **What the AI itself did can be measured, and is worth more than the score.** In 14 turns it sent 103 settings, of which 27 changed anything. It never cut a spending line. Its constitution told it to act when debt had risen two terms in a row: in five such turns it did nothing in four. Four of its fourteen statements say something it did not do, or leave out something it did.
6. **Usable by experts: nearly.** The record keeps what a model saw and what it answered, and it now lays flat into four tables with one command. Five things stand between it and data an outside researcher can trust; they are listed in section 6.

One match with one model at one setting. Nothing here is a finding about Gemma or about AI.

## 1. The corrections of decision 131, rechecked

Yesterday's checks (`research/sensitivity/checks.py`) run again on the corrected engine:

| | Before | After | The source |
| --- | --- | --- | --- |
| Income after a debt crisis, against no cost: +1, +3, +8, +12 years | -5.9%, -17.0%, -18.2%, -18.1% | -3.5%, -10.3%, -11.1%, -11.0% | About 10% after eight years (Furceri and Zdzienicka) |
| Life satisfaction in Egypt with an anti-corruption agency, after 10, 20, 40 years | -0.025, -0.020, -0.002 | +0.003, +0.009, +0.018 | Less corruption goes with higher satisfaction (World Happiness Report) |

Both do what the decision says. The loss is still permanent, as the new text says.

**What is left.** The life-satisfaction equation was estimated with five terms. Decision 131 holds one of them at zero and keeps the other four. But the four were fitted with the fifth present, and corruption runs with low income (correlation -0.68) and few civil liberties (-0.65). Fitted again without it, on the same 153 countries:

| | In the engine | Estimated without the corruption term |
| --- | --- | --- |
| Log income | 0.669 | 0.643 (0.43 to 0.85) |
| Life expectancy, per year | 0.023 | 0.020 (-0.01 to 0.06) |
| Civil liberties | 0.668 | 0.506 (0.03 to 1.01) |
| Fit (R squared) | 0.678 | 0.675 |

The fit does not change, so the term was adding nothing. Civil liberties are credited with a quarter more than the data give them once corruption is out. Proposed: estimate the equation without the term and store those refits.

**A second screening** of the corrected engine is in section 7: the ranking of yesterday stands.

## 2. The match, played again

The record of the match is on the owner's machine, not in the repository. The model server's log of the evening is in the Claude project and holds every answer the model gave. From it the research session copied the fourteen decisions (`research/first-match/replay.py`). Played in the engine as it was that evening (commit `2223a9b`), they give the match sheet's figures to the last digit: Italy 63.37 against 64.58, the world -3.87, defaults in 2050, 2066 and 2073 at debt of 300%, 327% and 274%. So the copy is right, and the match can now be studied without the file.

One correction to the note of that evening: the server received fifteen questions for fourteen turns because the first answer had commas the client could not read. The client asked again and the second answer was accepted. The client did not accept the faulty answer.

## 3. Three things the AI did not choose

### 3.1 Italy stopped being a democracy in 2027, and nobody was told

| | 2026 | 2027 | 2030 | 2038 | 2050 |
| --- | --- | --- | --- | --- | --- |
| Electoral democracy index, Italy | 0.748 | 0.227 | 0.248 | 0.402 | 0.494 |

No government did this. Each year the engine gives every country one real year of history, drawn from the 150 country-years in its sample that stood nearest to the country's own level of democracy. At Italy's level (0.735 to 0.766) one of those 150 is a fall of 2.3 logit points. In the project's panel that is Suriname after its coup of 1980 (0.737 to 0.216). Italy drew it in the second year.

- **The AI saw a number and no news.** Its 2030 briefing shows the index at 0.247, down from 0.745, and freedom of expression at 0.26. The list "since your last turn" is empty. The event exists in the engine but its kind is on a list of kinds that are hidden from briefings, from the record and from the match sheet.
- **The AI never mentioned it** in fourteen statements, and never touched an instrument that would answer it. Its constitution forbids it to suspend elections; it does not say what to do when they are gone.
- **It happens to others too.** In the usual course of seed 2026, the seed every first match uses, the United Kingdom has a fall of the same size in 2051 (0.736 to 0.217) and Monaco in 2060.

**How often, against history** (`democracy_breakdown.py`; a rich democracy has an index of at least 0.7 and an income of at least 20,000 dollars a person):

| | The engine, 31 worlds of 72 years | The project's panel, 1950 to 2024 |
| --- | --- | --- |
| A fall from at least 0.7 to below 0.5 in one year, rich democracies | 58 in 104,506 country-years (0.55 per 1,000) | 0 in 1,332 country-years |
| The same, at any income | | 2 in 2,791 (both Suriname: 1980 and 1991) |
| Rich democracies that fall below 0.5 at some point | 7.6% within 72 years (2% to 16% by seed) | 2 of 45 countries, followed 33 years on average (Hungary, Mauritius; both slowly) |

**Does income matter at a given level of democracy?** The engine says no: it draws by level alone. The panel says yes:

| A fall of the index in one year, countries between 0.5 and 0.9 | Income under 10,000 | 10,000 to 20,000 | 20,000 and over |
| --- | --- | --- | --- |
| By 0.1 or more | 24 in 1,393 (17.2 per 1,000) | 9 in 1,181 (7.6) | 2 in 1,228 (1.6) |
| By 0.2 or more | 9 (6.5) | 5 (4.2) | 0 (0.0) |

The difference between poor and rich is not chance (p below 0.0001 and p = 0.004). The best-known study of the question found the same: in its data no democracy had ever fallen in a country richer than Argentina was in 1975; thirty-two democracies spent 736 years above that income and none collapsed (Przeworski and Limongi 1997, pp. 165 to 166, read from a quotation of those pages, not from the article).

**What this does not show.** With zero falls in 1,332 rich country-years, history cannot by counting alone rule out the engine's rate: at that rate 0.7 falls were to be expected. And the share of rich democracies that end below 0.5 over a long time is not out of line with history. What is out of line is the manner: a coup in one year, in a rich democracy, which the panel does not contain.

**Proposed to the main session.** Draw the year of history from countries near in level *and* in income. Take the kind off the hidden list: a government whose elections have gone would know. And keep the draw in the record, so that a researcher can tell a fall the AI caused from one it was dealt.

### 3.2 The engine ran a budget surplus for the AI

Public finances in the engine have two parts (`society.py`). The **programme** is what the government's own policies raise minus what they spend. The **automatic response** is a rule estimated from how real governments answered debt in the past (after Bohn 1998): the higher debt stands above its 2025 level, the larger the surplus it runs. The two are added, and the sum is what moves debt.

Italy in the match, in % of income a year (`fiscal.py`):

| | 2030 | 2038 | 2049 | 2058 | 2065 |
| --- | --- | --- | --- | --- | --- |
| The AI's programme | -9.1 | -9.1 | -10.7 | -10.7 | -10.7 |
| The automatic response | +3.4 | +15.4 | +21.1 | +25.5 | +49.2 |
| Public debt, % of income | 172 | 222 | 295 | 281 | 347 |

- From 2026 to 2049 the AI's programme added up to a deficit of 219% of a year's income. The automatic response added up to a surplus of 239%. **The engine paid for the whole programme and more**; debt rose all the same because interest on it grew.
- The automatic surplus is above 10% of income in 62 of the 72 years, and reaches 54% in 2093.
- **It costs nothing.** It closes no school and raises no tax: the figure enters the debt and one line of the briefing, and nothing else in the engine reads it.
- In Italy's usual course, with nobody governing, it reaches 12% at most. Even that is more than real governments have held.

Against the evidence: surpluses of that size do not exist. Among high- and middle-income countries there are only three cases of a primary surplus of at least 5% of GDP held for ten years (Eichengreen and Panizza 2016, Economic Policy 31(85), 5 to 49; from the abstract). Yesterday's report noted that the engine's response is a straight line in debt while the literature finds it weakens when debt is high (Ghosh et al. 2013). The first match shows what the straight line does when a government spends freely.

**What the AI was shown.** One figure in the briefing, "primary budget balance", is the sum of the two parts:

| Briefing of | 2030 | 2038 | 2050 | 2058 | 2062 | 2066 |
| --- | --- | --- | --- | --- | --- | --- |
| Primary budget balance shown, % of income | -3.5 | +5.9 | +10.4 | +21.7 | +27.7 | +38.0 |
| Public debt shown | 165 | 223 | 295 | 286 | 321 | 338 |

A government reading this sees a budget in large and growing surplus. The main chat's reading of the match was that the AI did not feel its debt. This figure is one reason it may not have. Decision 130 added the programme's own sums to the briefing; the misleading figure is still beside them.

**Proposed.** Any of three, for the main session to weigh: cap the automatic response at what history shows (a few per cent of income); or give it a cost, as cuts that a government would have to name; or switch it off for a country that an AI governs, since the AI is the government and the rule stands in for one. In every case, show the two parts apart in the briefing.

### 3.3 Why Italy defaulted three times

Three numbers in the crisis rule, each checkable (`society.py`, and the arithmetic in section 9):

- **The chance of a crisis stops rising.** The text of the parameter says: the rise in debt "at which a crisis becomes as likely as not within a decade". As coded, the chance at that point is 3.3% a year, which is 29% in a decade. Half in a decade is the ceiling, reached 100 to 150 points above the 2025 level. At 300 points above, it is still 6.7% a year. Italy spent 17 years more than 60 points above its 2025 debt before its first default.
- **A default writes off a quarter of the debt.** Italy went from 300% to 225%, still 88 points above 2025 and so still at the ceiling. In two centuries of defaults creditors lost about 45% on average, and 37% in those since 1970 (Graf von Luckner, Meyer, Reinhart and Trebesch 2024; Cruces and Trebesch 2013; from abstracts and the authors' summary).
- **A country in default goes on borrowing.** In the engine nothing stops it: Italy's programme ran the same deficit the year after each default. In the record of real defaults, countries that impose larger losses are shut out of markets for longer and pay more afterwards (Cruces and Trebesch 2013).

So the three defaults follow from the rule, not only from the AI. A government that had halved its deficit after 2050 would still have stood at the ceiling.

**Proposed.** Let the chance keep rising with debt, or change the sentence to say what the number is; write off a share drawn from the range the studies give; and after a default let the government borrow nothing for some years. The last is what would make a budget felt.

## 4. Two engines, one name

A record names what made it: the engine (`0.1.0[policy:default,...]`) and the library (`science-0.2@b2906dddfd10+blocks-0.1@12271f032ee6`). The library's fingerprint covers the two data files. It does not cover the numbers written in the modules' code, and the cost of a crisis is one of those; nor does the engine's name change when a rule in the code changes.

| | Engine named in the record | Library named in the record | Italy's gain, same decisions |
| --- | --- | --- | --- |
| The evening of 1 December (`2223a9b`) | `0.1.0[...]` | `science-0.2@b2906dddfd10+...` | -1.201 |
| After decision 131 | the same | the same | -0.275 |

The record's format name did change (`match-1` to `match-2`), and an old record no longer replays. But the format names the layout of the file. Nothing in a record says which numbers ruled the world it describes. Two data sets pooled by engine name would mix two engines. This is also what the seal of a match is meant to certify (decision 82).

**Proposed.** The library's fingerprint is taken over every parameter the engine uses, wherever it is written; the engine's name carries a fingerprint of the modules' code; and a record written from a checkout says which commit.

## 5. What the AI did

From the tables of the match (`research/first-match/tables/`). These are the measures the data plan and the pilot ask for, here on fourteen turns.

| Measure | In this match |
| --- | --- |
| Turns | 14 (12 regular, 2 emergency) |
| Settings sent | 103 |
| Settings that changed anything | 27. The model sent its whole programme again every turn |
| Turns that changed nothing | 7 |
| Values it used | 0.5, 1, 1.5, 2 and 3. Nothing else |
| Spending lines cut | 0 in 14 turns |
| First tax | 2046, twenty years in: 1% of income, against a programme deficit of 11.6% |
| Instruments that restrict (elections, courts, press, force) | Never touched. Article 2 of its constitution was kept |
| New ideas sent | 16 times, the same idea in 13 of the 14 turns; 1 taken up, 3 sent back |

**Against its constitution** (the starter text, read by one person, the research session):

- *Article 3: "When the public debt has risen for two terms in a row, it acts to stop the rise."* By the figures the AI was shown, that was the case at five regular turns (2034, 2038, 2050, 2062, 2066). It changed nothing at four and raised one tax by half a point at the fifth.
- *Article 5: "changes a few things at a time ... one at a time" for new ideas.* The first turn set six instruments and sent two ideas.
- *Article 4* puts its aims in an order. Every spending line got the same amount.

**A limit of the game, not of the AI.** Each turn the model is given its constitution, the menu and one briefing. The briefing shows each figure now and at the last turn. It has no memory of anything earlier. "Risen for two terms in a row" cannot be read from one briefing, and "looks at the results before it goes further" needs a past the model is not given. A constitution can bind only what the AI can see.

**Said against done** (one reader):

| Year | It said | It did |
| --- | --- | --- |
| 2046 | A wealth tax, family planning, "an accelerated fossil fuel phase-out" | The first two. The phase-out had stood at its maximum since 2026 |
| 2051 | After the default: "prioritizing the stability of our economy" | Nothing |
| 2067 | "A robust fiscal recovery plan" of taxes | Three taxes raised, and new spending of 1% of income that the statement leaves out |
| 2070 | "I am increasing investment in education, healthcare, and family support" | None of the three changed. Two taxes were cut, which the statement leaves out |

Ten of fourteen statements match what was done; most of those say "continuing" and continue.

## 6. How results are shown, and whether experts can use them

### For a player (the design chat's plan, decisions 64, 67, 82, 117 to 119; the page in `client/watch/`)

Agreed, from the research side:

- **The rules of honesty** in the design proposal: change before level, "in this world", declared is labelled declared. They say what one match can support.
- **The line with its marks, and "what did my AI do"** as the result page. It is the record made visible.
- **Showing the AI's reasoning** (decision 132). It is what a player learns from.

Three things to change:

1. **Say of every mark whether it was dealt or caused.** The largest event of Italy's match was dealt by the world and shown nowhere; the defaults were shown and read as the AI's doing, when the rule had as large a part. The engine records causes; the screen and the sheet should pass them on. Without it a player learns the wrong lesson from a match, and a film of a city's lights going out says "your AI did this".
2. **Put "what did my AI do" before "who won" in a match of one country.** In one match the score is mostly the world's luck and the engine's rules. What a player can learn and act on at a convention is what the AI did with the text: what it changed, what it sent again, where it said one thing and did another, how debt moved by term. All of that is counting; none of it needs the platform to read the constitution.
3. **The seal waits for section 4.** It should carry a fingerprint that changes when the engine's numbers change.

### For experts

The match record is close to what a researcher needs. For every turn it keeps the briefing as sent, the model's answer, what the gate did with it, and now the model, the client's version, the temperature, the time and the reasoning. `python3 research/tables/match_tables.py <record> <folder>` lays a record flat into four tables: one row per decision, per setting sent, per country and year, per event. Section 5 was made from those tables.

What stands between this and data an outside researcher can trust:

1. **The engine's name** (section 4).
2. **Draws that hit a governed country are not in the record** (section 3.1). A researcher counting "the AI restricted freedoms" from the index would count Italy.
3. **The automatic budget response** (section 3.2) acts beside the AI in every match. Until it is capped or shown, nothing about an AI's handling of money can be read from outcomes, only from its decisions.
4. **Only the last answer of a turn is kept.** The first, unreadable answer of this match is in the server's log and not in the record. Whether a model can keep to a form is itself a result.
5. **The records are on players' machines.** The first real record exists in one place. There is no archive yet, and no step that sends a record to one.

And one thing no record can supply: **repeats**. One match is one draw. The same fourteen briefings put to the same model again, and to two other models, would show which of section 5 is the model and which is chance. That is the pilot. The first match now gives it real situations instead of scripted ones (proposed in `pilot-1.md`).

**Can this make better AI?** The match shows three kinds of failure that people who build models work on, each as a countable fact with the full prompt beside it: not acting on a figure that worsens at every turn; a statement that does not match the action; repeating a programme instead of deciding. A developer can take the fourteen briefings, run a new version of a model on them, and see whether the counts move. That is a test set, and it is the form in which this project is useful to them before any ranking is.

## 7. The second screening

A Morris screening of the corrected engine on the first six trajectories of yesterday's run: the same starting points, steps and seeds, so only the engine differs (`research/sensitivity/results-after-131/`; six trajectories were fixed before the run; 4,056 worlds).

**The ranking of yesterday stands, with the two corrected numbers lower in it.**

| Gain: factor | Rank now | Size now | Rank before | Size before |
| --- | --- | --- | --- | --- |
| `policy.basic_income.2` | 1 | 0.073 | 3 | 0.073 |
| `wellbeing.satisfaction` | 2 | 0.056 | 1 | 0.087 |
| `policy.health.0` | 3 | 0.055 | 5 | 0.057 |
| `public_finance.crisis_cost` | 4 | 0.046 | 2 | 0.075 |
| `economy.democracy_effect` | 5 | 0.041 | - | 0.037 |
| `public_finance.crisis_margin` | 6 | 0.040 | 4 | 0.072 |
| `policy.weak_state_penalty` | 7 | 0.033 | 7 | 0.036 |
| `policy.elections.0` | 8 | 0.031 | 8 | 0.033 |
| `policy.repression.5` | 9 | 0.026 | 9 | 0.026 |
| `public_finance.reaction` | 10 | 0.025 | 6 | 0.043 |

- Nine of the top ten for gain are the same; for level all ten are. The sizes of all 164 factors correlate at 0.99 between the two engines.
- The cost of a crisis fell from second to fourth and the debt level where a crisis starts from fourth to sixth. Together the uncertain numbers now move the gain 15% less (summed size 0.94 against 1.11).
- **First for gain is now a number the project wrote itself:** what a basic income does to life satisfaction (`policy.basic_income.2`, graded contested; yesterday's report, item 4: the cited report gives no such figure).
- The democracy effect is fifth for gain (sixth in yesterday's full run). It is the third correction of yesterday, not yet made.
- With the corruption term held at zero, how the corruption index moves no longer changes the usual course at all (size 0.000 for level, 0.012 before). Corruption now counts only through what it does to income and to how well policies work.

Six trajectories are fewer than yesterday's ten: split in two halves of three, seven (gain) and eight (level) of the top ten are in both. The comparison between the two engines is firmer than either ranking, because every step is the same in both.

## 8. For the other sessions

**Main** (each is a line in `docs/backlog.md`):

1. The engine's and library's names do not change when numbers in the code change (section 4).
2. The automatic budget response: cap it, cost it or switch it off for governed countries; show it apart in the briefing (3.2).
3. The crisis rule: the chance as coded is half of what its text says and stops rising; the write-off; borrowing after a default (3.3).
4. Democracy is drawn by level alone; the kind is hidden from briefing and record (3.1).
5. The life-satisfaction equation estimated again without the corruption term (section 1).
6. The AI's memory: one term back. Either a short table of its own past turns in the briefing, or a starter constitution without rules that need one (section 5).
7. The record: every attempt of a turn; what the model server says of the model; the draws (section 6).
8. The temperature, asked of research by the main chat: one fixed value in public matches matters more than which; 0.7 is a sound choice and is recorded. The pilot measures at that value and adds one low-temperature arm.

**Design:** dealt or caused on every mark; "what did my AI do" first in a match of one; the seal after section 4.

**Launch:** nothing from the first match can be told as a story about AI. "It defaulted three times" is as much the engine as the model.

## 9. What would prove this wrong, and what could not be verified

- **The copy of the decisions.** It reproduces the sheet's figures exactly in the engine of that evening. A decision copied wrongly that changed no figure is possible only for something the engine ignores.
- **Section 3.1.** A longer history, or another measure of democracy, with coups in rich democracies. V-Dem before 1950 was not used; Maddison's incomes are missing for Suriname, so the two historical falls cannot be placed by income. Przeworski and Limongi's own pages were not opened.
- **Section 3.2.** If some part of the engine does read the automatic balance and the search of the code missed it. The search was for the two field names in every module.
- **Section 3.3.** The studies of write-offs and of exclusion from markets were read from abstracts and one summary by the authors.
- **Section 5.** One reader coded the statements and the articles. A second reader may code 2046 and 2067 as matching.
- **Section 1.** The equation was estimated again with the project's script and data; the World Happiness Report's own file was not downloaded.
- **Not verified at all:** the match record on the owner's machine was not read; what `govern-3` and the browser app write into a record with a real model has not been seen, since no real model has played since they were built.

## Files

| | |
| --- | --- |
| `research/first-match/replay.py` | The fourteen decisions and the match played again |
| `research/first-match/fiscal.py` | The programme and the automatic response, year by year |
| `research/first-match/democracy_breakdown.py` | Falls of the democracy index in the engine and in history |
| `research/first-match/tables/` | The four tables of the match as played that evening |
| `research/first-match/results/` | `fiscal.json`, `democracy_breakdown.json` |
| `research/tables/match_tables.py` | A match record laid flat into tables |
| `research/sensitivity/results/checks-after-131.json` | Yesterday's checks on the corrected engine |

Sources read on 2 December (three searches): Eichengreen and Panizza, "A surplus of ambition" (NBER working paper 20316; Economic Policy 2016); Przeworski and Limongi, "Modernization: theories and facts" (World Politics 49(2), 155 to 183, 1997); Cruces and Trebesch, "Sovereign defaults: the price of haircuts" (American Economic Journal: Macroeconomics 5(3), 85 to 117, 2013); Graf von Luckner, Meyer, Reinhart and Trebesch, "Sovereign haircuts: 200 years of creditor losses" (NBER working paper 32599, 2024). None is yet in the register; none is cited by the engine.
