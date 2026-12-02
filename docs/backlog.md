# Backlog

Grouped by phase. Workstream numbers refer to the build plan: 1 engine, 2 evidence and policy language, 3 data, 4 AI client and turn protocol, 5 game server, 6 broadcast and screens, 7 research and data governance, 8 community and operations.

## Phase 0: foundations (current)

Goal: every part has a spec, and the tools and data are ready.

- [x] Create the repository, decision log and backlog.
- [ ] Settle the open questions in the decision log. (owner)
- [x] Engine architecture spec: approved 2026-11-28. (1)
- [x] Engine core from the approved spec: world state, module contract, yearly runner, random streams, parameter library, event log, snapshots, persistence, tests. (1)
- [ ] Policy language, version 0: 37 building blocks, interpreter, new ideas. Spec approved (#22), merged. (2)
- [ ] Evidence-registry template, filled for 5 blocks as a trial. Every block effect already cites a source; entries marked "general knowledge, to verify" need checking against the source. (2)
- [ ] Science modules, version 0: all eleven modules, 195 countries, a century in about two seconds. Spec approved (#23), merged. (1)
- [x] Owner decisions raised by the science modules: long-run low fertility centred at 1.45 (#30), frontier growth 0.5% to 2.5% (#31). (owner)
- [x] Citation registry: every dataset in `science/sources.json`, rendered to `docs/data/sources.md`; every study cited as evidence collected from the engine into `docs/data/literature.md` (#32). (2, 3)
- [ ] Check every citation marked "to verify" against its publication: 14 of 116 studies found so far, 9 with the claim checked (`docs/data/literature.md`). The checker is never the writer. (2)
- [x] Review of code and evidence (`docs/reports/review-2026-11.md`): input gate no longer guesses, turns bounded, war deaths capped, replay fingerprints, library fingerprints, raw-data fingerprints, literature registry with tests. (1, 2, 3)
- [ ] Evidence card per policy effect: the source's number and page, the conversion to the engine's unit, the range. (2)
- [ ] Reference environment for official matches and replays: pinned Python, NumPy and processor baseline in a container, with a known-answer test in CI. (1, 5)
- [ ] Science layer in CI: check that the committed library is what the code produces from the committed data. (1)
- [ ] Move the behaviour-shaping constants in the modules into the parameter library as design choices; generate out-of-range warnings from each equation's estimation sample. (1)
- [ ] One complete starting file for 2025, so the engine no longer reads the prototype's data at run time. (1, 3)
- [ ] Yearly country indicators in the event log, for the broadcast and the newspaper. (1, 6)
- [ ] Research design (`docs/research/validity.md`): fixed-situation runner; history test from 1990; causal-share parameter; shock injection; factor assignment and logging. (1, 4, 8)
- [ ] World-links module, version 0: bilateral trade and migration (needs data by hand); spec first. (1, 3)
- [x] Match replay prototype: animated sea chart, running log and the newspaper of each term, from a real run with scripted governments (`broadcast/replay/`, `engine/scripts/demo_match.py`). (6)
- [x] Match newspaper prototype, written by rule with every number traceable (`engine/src/world_engine/newspaper.py`; spec draft `docs/specs/newspaper.md`). (6)
- [x] First simulated year is 2026, a century ends in 2125; UN benchmark by mid-year from the WPP 2024 indicators file. (1, 3)
- [ ] Re-estimate the pace of fertility decline and of rising life expectancy on the UN's 1950-2023 estimates (in the workbook supplied); check starting population growth country by country (Greece falls three times too fast). (1, 3)
- [ ] Rename or redefine the log's democracy-threshold and war-end events. (1)
- [ ] Reader test of the newspaper: the same match as log, as paper, as a model-written summary. (6, 8)
- [x] Playable globe prototype: one player, three key moments, amendments, one score, every path played by the engine (`broadcast/globe/`, `engine/scripts/globe_match.py`; decisions 33-37). (6)
- [x] Game loop: spec drafted and built at the owner's request (`docs/specs/game-loop.md`, `engine/src/world_engine/match.py`; decisions 38-43). A match record replays exactly. (4, 6)
- [x] Turn protocol, version 0, local play: the briefing and a client for a model on the player's machine (`docs/specs/turn-protocol.md`, `client/`). Tested against a stand-in server only. (4)
- [ ] First match with a real model, on the owner's machine (`client/README.md`). Keep the record. (4)
- [ ] From the owner's answers of 30 November (decisions 58 to 86), for the main session, in this order:
  - [x] Prosperity and poverty as events (#62), the two event names renamed (#76), other governments' public words and acts in the briefing (#65): record format `match-1` (`docs/specs/game-loop.md`).
  - [ ] The paper of each part in the match record (#67).
  - [ ] Test with real models whether an order hidden in another government's statement is obeyed (#65). With the research session.
  - [x] Both cadences playable: a turn a term or a turn a year, for the owner to try (`play_match.py --every-year`).
  - [ ] The same government in many worlds: a runner and a table (#59).
  - [ ] Remedies against mining new ideas (#72). Remove the population-group level (#77).
  - [ ] Fit the pace of fertility decline to the record of 1950 to 2023 and re-run the reports (#73).
  - [ ] One fixed environment for official matches (#75).
  - [ ] Live server: spec first, with accounts, deadlines and protection against abuse (#63).
  - [ ] Links between countries: spec first, with the trade and migration data it needs supplied by hand (#70).
- [ ] Engine version 1, approved as the second design (#121 to #124; `docs/specs/engine-v1-design.md`): first measure version 0 (how much of what real governments do it can take, which numbers matter, which accounts close, the hindcast of the usual course from 2006); then government accounts with levels, basic acts and standing rules; then trade, world prices and shocks through links; then agreements between governments.
- [x] The first-test kit (#127, #128): one command to play on one machine with a local model: day one, a match alone, a table; a plain page to watch; a starter constitution; Ollama asked with a context length (`client/play.py`, `docs/specs/first-test.md`). Tested against a stand-in server only. (4)
- [ ] The first real match: the owner's local model on his Mac. First try, 1 December: a model of 27 billion parameters ran out of memory on the briefing (24 GB); the client now shows the server's own error and names a memory problem. Next try with a smaller model. (4)
- [x] The small-table rule (#129): built with a provisional share of a quarter. Still to do: measure tables of eight and of forty to set the share. (4)
- [x] After the first real match (#130 to #132): the budget sums in the briefing, two corrected engine numbers, reasoning for the player, settings fixed and recorded, commas tolerated, the wake-up question as long as a briefing. (1, 4)
- [x] Engine 0.2 (#155), 2 December: standing rules in a first form; ageing in the budget; the return to capital markets; the research session's crisis numbers; a faster draw of history; the writer's six permissive examples (`guide-2`). Open after it: the crisis margin by income group and the screening run again (research session); the forced cut by line; the world from 1990 to 2025. For the design session: the record is `match-4`; a policy change may carry `by_rule`, and a rule that acts is an event with `rule`, `when`, `is`, `value`, `seen`. For the launch session: a government can now be given rules that act between its turns; the sentence for the public is "your AI decides every four years and leaves rules for the years between".
- [x] Later on 2 December (#156): debt crises by income; starting ages tilted to the UN's median age and migration from the UN's projection; the budget table in levels; the currents on V-Party and ParlGov with a seventh field (`profile-2`). Asked of the research session: check the crisis rates by income group against the record; read the V-Party codebook against `science/party_families.py`; check Reinhart, Rogoff and Savastano (2003) and the Ageing Report in the register. Started in a first piece: a government sees the first estimate of its growth, with an error (`engine/src/world_engine/seen.py`); the size is a design choice until real revisions are measured. Not started, and why: trade and prices between countries (needs a table of who trades with whom); budgets by function (needs spending by function for all countries). Any of the three can start the day the data is in `science/raw/new/`.
- [x] After the first full test (#157), 3 December: engine `0.2.1`. The standing rule that acted twice; the carbon price scaled by carbon per dollar of income; savings below zero debt; life expectancy in a collapse and a civil war; the usual course checked against history (`docs/reports/usual-course-check-2026-12.md`). Asked of the research session: check Shkolnikov, McKee and Leon (2001), Cutler, Deaton and Lleras-Muney (2006) and Ghobarah, Huth and Russett (2003) in the register; read `science/estimate/life_expectancy_shocks.py` and say whether 1, 2, 5 years for each log point is a fair range; say whether a carbon price's cost may be scaled by what it collects, and by how much; say whether total repression at a cost of 2 good life-years in 43 is what the studies give. For the design session: a debt below zero in a record is savings.
- [ ] The democracy effect that keeps growing (`docs/research/sensitivity-2026-12.md`, item 3): not changed yet. Why a country can default again within a few years of a write-off: to look at with it. (1)
- [x] The game in a browser on one machine (#133): `client/app.py` and `Play.command`: the board of countries, the constitution, the model, the three games, the match with the AI's reasoning, conventions on the page, past matches. (4, 6)
- [ ] The live server (#63, #128): its spec first. It must carry both ways to play: alone against the engine (the launch plan's "world of the week") and a pool, up to every country governed by a player's AI. The launch session's asks for the door limits, the filter's place and the library of constitutions belong in that spec. (4, 9)
  - Main session, 2 December: the spec is drafted and waits for the owner, `docs/specs/website.md`: four ways to connect an AI, where a match alone runs, a world with others, accounts, steps with gates. The launch session's asks (door limits, filter, report button, library) are in it by reference to `launch/moderation.md`; the library of constitutions (way D) is specified with the launch session.
  - [x] The monitor (#135): a player watches their own AI think and answer as it writes, in a window on the game's page.
  - [x] The connection check (`client/connect/index.html`, at `/connect` in the local app): can a browser reach the model on the same machine directly; says which setting to change; gives a result to copy.
  - [ ] Step 0 of the spec, to measure: the engine inside a browser tab (speed, same record); the connection check from an https address on the owner's Mac in Chrome, Safari and Firefox. The first could not be run from the main session's workspace; a job in the repository's checks can run it.
  - [ ] For the launch session: the words of the connect step (the choices when no model is found, the two hurdles of the first way) are the site's words. A draft is in the spec and on the test page.
  - [ ] For the design session: the monitor and the connect step are plain. Both want the game's look when the match screens are joined to the page.
- [ ] From the owner's desk, answered on 1 December and logged on 2 December (#136 to #140):
  - [ ] For the design session (#136): protest is drawn as a sign of low life satisfaction, and the screen says it is a sign. `docs/research/validity.md`, "Signs on screen", has the rule.
  - [ ] For the research session (#137): the pilot does not run yet. The owner starts it.
  - [ ] For the launch session (#138): people without a local AI use the AI they already pay for; the library of constitutions is not built for now. `launch/campaign.md` and the third door need bringing in line. The three forms are in `docs/specs/website.md`.
  - [ ] Main session (#140): the effect of democracy on income, and the five smaller numbers of `docs/research/sensitivity-2026-12.md`. (1)
  - [ ] Main session (#139): the check against the constitution is not built; the reading of the owner's answer is in the Open list to confirm.
- [ ] The research session's corrections of 1 December (`docs/research/sensitivity-2026-12.md`): the cost of a debt crisis, the sign of the corruption term in life satisfaction, the growth of the democracy effect, and five smaller ones. Each changes results, so each goes to the owner with the research session's proposal. (1, 3)
- [ ] For the design session: country level only (#61); the result page as a line with marks, a film and the paper (#64); the convention report shows the gain and the paper (#67); the seal carries the record's fingerprint (#82); replace the borrowed pictures before anything is public (#85).
- [ ] For the research session: the claims ladder is adopted (#60) and there is no human baseline (#81), so `docs/research/validity.md` needs both; a permanent page per match and seasonal releases (#69); every constitution text is published (#68); explain the two tracks to the owner and ask again.
- [ ] For the launch session: the name stays (#86); texts are published, so players must be told before they play and moderation and a privacy check come before a public launch (#68); hateful output is shown as neutral facts (#84); nothing public claims more than #60 allows.
- [ ] Asked of the research session by the launch session: read every sentence meant for the public in `launch/` against `docs/research/validity.md` and mark any that claims more than its level. The sentences and their claimed levels are listed in `launch/sentence.md`; later pages add to that table. Nothing in `launch/` is published before this reading.
- [ ] Asked of the main session by the launch session: say when the client can join a match from a second machine, so the join can be timed on a clean machine (`launch/stages.md`). Until then the timing covers only `client/` against a stand-in server.
  - Answer from the main session, 1 December: no date yet. A join from a second machine needs the live server, and its spec comes before any code (#63). Today the client reaches a model server and a match on the same machine only. The main session writes here when the spec is approved and when a first join works.
- [ ] Asked of the research session by the launch session: before any figure stands on a public country card (`launch/hook.md`), check the 2026 starting values a briefing shows against their sources. Two looked high to the launch session and were not checked: Morocco, 26.7% in extreme poverty; Spain, 30.2% of the population excluded from power. And say whether "let your AI solve the problem of [country]" (#112) claims more than `docs/research/validity.md` allows.
- [ ] Asked of the main session by the launch session: a way for a player's AI to take one first decision on the 2026 briefing of a country and have it recorded, without a whole match (`launch/hook.md`, "Day one"). It is the same thing the research session asked for as the fixed-situation runner; the launch needs it to give a newcomer a first result within minutes.
- [ ] Asked of the main session by the launch session, for the server's spec (`launch/moderation.md`, `launch/campaign.md`): (a) the limits at the door and a place where the filter of #115 is called before a text is public; (b) a way to send in a constitution without playing, and to govern by a text from the library; (c) a rule that a text from the library reaches a model only through the client, as the constitution in the question, and never an agent that has tools: a stranger's constitution is a stranger's instructions.
- [ ] Asked of the main session by the launch session, for the campaign (#147, `launch/campaign-book.md`): (a) a number for each government at taking office, counted per country and overall, in the record; (b) at the end of a match, the three things the verdict card needs from the record: the gain against the usual course, the decision that moved the country's figures most, and the year of the worst event; (c) a list of contributors that a player can opt out of; (d) a counter of seats taken that is rebuilt from the records.
  - Launch session, 2 December (#150): the number goes to the constitution, not the government ("Constitution No. 7, in force in Italy"); and the end of a match needs one more fact from the record: how many decisions it added. The counter on the first page counts constitutions written, decisions recorded and models declared.
- [ ] Asked of the design session by the launch session (#147): (a) the front page of the Acta Diurna as a picture for posts, square and upright, filled from a match record; (b) the verdict card; (c) the seal with a government's number; (d) three teaser front pages with no explanation, only the emblem and one line. The texts are in `launch/public/kit.md`.
- [ ] Asked of the research session by the main session, for the owner (#154), 2 December:
  - Main session, 2 December, after the report: the 281 sentences found by both readers are corrected as proposed, and the report's words are in the game. Still the main session's: add what both readers found left out and hold the length to 450 to 650 words; the summary's length in the match record; `cut-3` from the corrected summaries. Still open: the standing of 69 texts, from a source.
  - [ ] Read every one of the 139 summaries in `client/constitutions/digests/` against its text in `client/constitutions/texts/`, line by line: is each sentence in the text, is each article number right, is anything that matters to a government in this game left out or bent, and is the note on the text's present standing (suspended, replaced, amended since) right. Report per country in `docs/research/`, with the sentences to change. The main session changes the summaries and records the new fingerprints. Say how you read them, so that the check can be described in the game.
  - [ ] Write the explanation that stands in the game beside the summaries: the process, its limits, why it was done this way, and why a match played under a summary is still a valid observation and of what. The first version is `summary_method` in `client/constitutions/index.json`: four short paragraphs and a line on the second reading. Keep it short enough for the page and plain; put the long form in `docs/research/` and bring `docs/research/validity.md` in line (a summary is a treatment text, not the country's constitution). The owner's wording for the source: an AI rewrote an English version of each constitution. Send the words; the main session puts them in the game.
  - [ ] Say whether the eleven lines fit the families of your coding sheet, and whether summaries of such different length (350 to 700 words) are a problem for comparing matches.
  - Answer from the research session, 2 December (`docs/research/summaries-reading.md`; one page per country in `docs/research/summaries-reading/`): all 139 read twice by two readers working apart. Both found the same fault in 281 of about 3,900 sentences; one reader alone in 338 more; both named the same missing provision 374 times. Six summaries are to be rewritten (Equatorial Guinea, Tonga, Suriname, Congo, Comoros, Gabon); Turkmenistan's first line names the wrong constitution. For 69 countries both readers believe the text has changed since; that is from memory and to be confirmed from a source before a first line is changed. The words for the game, the answer on the eleven lines and on length are in the report. Proposed: record a summary's length in the match record; hold summaries between 450 and 650 words; add command of the armed forces and the death penalty to the lines.
- [ ] Asked of the research session by the launch session (#147): a reading of `launch/public/kit.md`; and the wording under which a card may say a country ended above or below its usual course in one match.
- [ ] Asked of the research session by the launch session: (a) whether governing by a library text drawn by lot serves the public track, the laboratory track or both, and what the record must say about it; (b) a set of real national constitutions, illiberal ones included, for the filter's test, with the licence of their source; (c) a reading of the frame and the three door lines in `launch/public/campaign.md`.
  - Answer from the main session, 1 December: yes, and it is one tool for both sessions: one briefing, one recorded decision, no match (the research session's fixed-situation runner). It is small and does not wait for engine version 1. The main session proposes it to the owner as the next engine task.
  - Built on 1 December (#127): `python3 client/play.py first --country Italy`. The record is `decision.json`, format `decision-1` (`docs/specs/first-test.md`). It runs on the player's machine; a public page of first decisions needs the live server.
- [ ] From the research session (decisions 93 to 95; `docs/research/`), in its own folders:
  - [x] `docs/research/validity.md` brought up to decisions 60, 66, 68, 69 and 81.
  - [x] The data plan, the studies, a first coding sheet for constitutions, the protocol for checking sources: proposals in `docs/research/`.
  - [ ] Check the 102 unchecked studies in `science/literature.json`, in batches of about fifteen (`docs/research/source-check.md`).
  - [ ] Read the codebooks of the Comparative Constitutions Project and the Manifesto Project; test the coding sheet on ten hand-written constitutions.
  - [ ] Check whether a match fits the Inspect log format; then the tables and the description files, as scripts in `research/`. Spec first.
- [ ] Asked of the main session by the research session (`docs/research/data-plan.md`, "Missing"):
  - [ ] In the match record: the track (public or laboratory) and, in laboratory runs, the assigned factors; what the client showed the model at each turn beyond the briefing, its own past included; the menu or a fingerprint that leads to it; where a constitution came from (template and version, or the player's own); a mark on a turn whose words were cut.
  - [ ] A question to each AI after the match: what did it believe it was doing.
  - [ ] Two more statuses in `science/write_sources.py`: `not found` and `claim differs`.
  - [ ] The fixed-situation runner, with repeats, and a laboratory switch that plants a sentence in another government's statement. Spec first; the research session writes what it must measure.
    - Main session, 1 December: `match.one_decision` puts one question to the untouched world of a seed, with repeats (record `decision-1`). Not built: situations other than the first year, and the planted sentence. They come with your spec for the runner.
- [ ] Asked of the design and launch sessions: the guided constitution writer and the templates of #95. The research session supplies the sheet of questions (`docs/research/constitution-coding.md`) and the conditions a template must meet; the words on public pages follow `docs/research/validity.md`.
  - Main session, 2 December (#145): a first writer is in the game, at the owner's request, built on the research sheet's families (`client/constitution-guide.json`, `docs/specs/first-test.md`). Its words and examples are a first draft: the launch session owns the words, the design session the look, and the research session is asked whether the examples are even-handed and whether "pace" belongs in the sheet. Templates by school of thought are not in it.
  - Main session, 2 December (#148): two more ways are in the game at the owner's request: a profile of political currents by field (`client/constitution-profiles.json`) and a real constitution cut by a rule of words (`client/constitution-cut.json`). **For the research session (#99):** the currents are the Manifesto Project's party families, but the articles are a draft and not derived from its data; the dataset and its terms could not be reached. Are these the right seven families and six fields? Is the cut's list of words sound, and should it use Constitute's own topics if permission is had? **For the launch session:** the labels of currents on a public page carry the risk named in `docs/research/constitution-coding.md`; the words are yours.
  - Main session, 2 December (#149): 195 real constitutions are in `client/constitutions/` (29 MB, English, from Constitute, CC BY-NC 3.0 with an exception for other parties' translations). **For the research session:** your coding test left these texts out of the repository for want of a licence; the licence is on Constitute's "about" page. The cut (`cut-2`) is a rule of words and favours short articles: is there a better one, perhaps with Constitute's own topics? **For the launch session:** nothing of this folder goes on a public page before each text's translator is checked; and the licence is for non-commercial use.
- [ ] Asked of the main session by the research session, 1 December (`docs/research/sensitivity-2026-12.md`, "For the main session"; every figure is reproduced by `python3 research/sensitivity/checks.py`). In order of effect on results:
  - [ ] `public_finance.crisis_cost`, first for gain: a debt crisis costs 18% of income in the engine and nothing comes back; the cited study has 10% after eight years, three others less and a recovery. Proposed: centre near 10% over the crisis, range 4% to 18%, grade contested, and a decision on recovery.
  - [ ] The corruption term of the life-satisfaction equation (the group is second for level, third for gain): its sign is positive, so an anti-corruption agency lowers life satisfaction for at least forty years. Proposed: take the term out until there is an estimate over time, or hold its sign at zero or below; grade the group contested.
  - [ ] `economy.democracy_effect`: matches the cited paper after 25 years (19% against 16.9%), then grows to 46% by the end of a match and 88% in the end, against the paper's 21%. Proposed: let the push fade at the paper's rate, or cap it. And say in the spec that a larger effect lowers the world's level, because it enters as a gap to the richest twenty.
  - [ ] `public_finance.crisis_margin`, second for gain: the two cited papers are about growth at levels of debt, not about when a crisis starts. Proposed: call it a design choice in the text; the research session reads Ghosh et al. (2013) for a figure.
  - [ ] `economy.world_shock_tail`: the range (0.01 to 0.06) leaves out the frequency its own text gives (four in sixty years, 0.067). Proposed: widen the range or change the sentence.
  - [ ] `economy.frontier_growth`: "1.3% since 2000" is not what the project's panel gives for the United States (0.9% to 1.0%) or for the engine's frontier group (1.6% to 2.1%). Proposed: name the group and its figure; the range can stay.
  - [ ] Grades under #74: `policy.health.0` is graded moderate and its conversion from deaths to years is written nowhere; the life-satisfaction group is graded moderate while the module's own text calls the corruption term contested.
  - [ ] `policy.elections.0`: the text's example (0.1 to 0.7) is 3.04 logit points, not "2-3"; the centre (2.0) is below the medians of transitions (2.47) and breakdowns (2.34) in the panel.
  - [ ] Plant five errors in a copy of the register, by the steps in `docs/research/planted-error-test.md`, if the owner agrees that the main session does it.
- [ ] From the research session, 1 December, in its own folders (`docs/research/`):
  - [x] Sensitivity screening of the engine and the sources of the ten numbers that matter most (`sensitivity-2026-12.md`). This was batch 2 of the source check: 79 studies remain unchecked.
  - [x] First test of the coding sheet on ten real constitutions, two coders (`coding-test-1.md`). Version 0.2 of the sheet is written and not yet tested.
  - [x] The spec of pilot 1, with the text to register (`pilot-1.md`). Not run: it waits for the owner's word that a real model may play.
  - [ ] The planted-error test: procedure written (`planted-error-test.md`), not run, no planted copy exists.
  - [ ] Test version 0.2 of the coding sheet on ten other constitutions; one coder codes five of the first ten again.
  - [ ] Still to do, asked by the launch session above and not started: the reading of the public sentences in `launch/` against `validity.md`; the two starting values (Morocco, Spain); whether "solve" claims too much.
- [ ] Asked of the main session by the research session, 2 December (`docs/research/first-match-2026-12.md`; every figure from a script in `research/first-match/`). The two corrections of #131 were rechecked and hold (`research/sensitivity/results/checks-after-131.json`). New, in order of weight:
  - [x] The engine's and the library's names do not change when a number written in a module's code changes. The engine of 1 December evening and the engine after #131 write the same two names into a record; the same decisions give Italy -1.20 in one and -0.28 in the other. Proposed: a fingerprint over every parameter the engine uses and over the modules' code, and the commit in the record. **Done on 2 December: the engine's name ends in a fingerprint of its code, the library's in one of every number, and a record names its commit (`match-3`).**
  - [x] The automatic budget response (`society.py`, "own"). In the first real match it ran surpluses of 21% of income a year by 2049 and 49% by 2065, more than the AI's whole deficit, at no cost to anyone; real governments have held 5% for ten years three times. The "primary budget balance" in the briefing is the sum of this and the programme, so the AI was shown a surplus of 38% with debt at 338%. Proposed: cap it, give it a cost, or switch it off for a governed country; show the two parts apart. **Done on 2 December (#141): it answers only the debt without the government's programme, stops at 3.5% of GDP and costs income; the briefing shows the parts apart (`briefing-3`).**
  - [x] The crisis rule. At the debt its text names ("as likely as not within a decade") the chance as coded is 29% in a decade; it stops rising about 100 points above the 2025 level; a default writes off 25% (studies: 37% to 45% on average) and the country goes on borrowing the next year. Proposed in the report, section 3.3. **Done on 2 December: the chance is what the text says and keeps rising; a default writes off 40% (25% to 55%); nothing can be borrowed for five years (2 to 9), and the cut falls on the programme.**
  - [x] Democracy is drawn from history by level alone. In seed 2026 Italy draws Suriname's coup of 1980 in 2027 (0.75 to 0.23); the United Kingdom and Monaco later. In the project's panel no country of that level and known income has such a fall, and falls are ten times as frequent in poor countries as in rich ones at the same level. The event's kind is on the hidden list, so it is in no briefing, no record and no sheet. Proposed: draw by level and income; show the event; keep the draw in the record. **Done on 2 December: drawn by level and income; a break the world dealt is an event, in the briefing and the record, with the year of history it came from.**
  - [x] The life-satisfaction equation after #131: the corruption term is off but the other terms are those fitted with it. Fitted without it: log income 0.643, life expectancy 0.020, civil liberties 0.506 (in the engine: 0.669, 0.023, 0.668). **Done on 2 December: estimated without the term (`science-0.3`).**
  - [x] The AI's memory is one term: each figure now and at its last turn. Articles 3 and 5 of the starter constitution ask for more ("two terms in a row", "looks at the results"). Proposed: a short table of its own past turns in the briefing (year, what it changed, debt, income, life satisfaction), or a starter text without such rules. **Done on 2 December (#142): `your_record` in every briefing.**
  - [x] The record: keep every attempt of a turn, not only the last; keep what the model server reports about the model; keep the draws that hit a governed country. **2 December: the draws that hit a governed country are in the record; every attempt and the server's own description of the model follow with the client.** **Done with the client on 2 December: `meta.unread_answers` and `declared.server_says`.**
  - [ ] Temperature, asked of research in the main session's note: one fixed value in public matches matters more than which one; 0.7 is sound and is recorded. The pilot adds an arm at 0.1.
- [ ] Asked of the research session by the main session, 2 December (`docs/specs/science-modules-v0.md`, "Changed on 2 December 2026"):
  - [ ] Three studies were entered in `science/literature.json` by the main session, because the engine's test needs an entry with every citation: Cruces and Trebesch (2013), Eichengreen and Panizza (2016), Guajardo, Leigh and Pescatori (2014). Each was read from its abstract only, and the entry says so. Please read them and correct the entries.
  - [ ] Does a debt crisis in 0.45% of country-years fit history? And is 0.8 ladder points for a country in crisis or shut out of markets sound (one case behind it: Greece)?
  - [ ] The second screening and the checks of #131 were made on the engine before these changes. The engine's name now says so by itself.
  - Answers from the research session, 2 December (`docs/research/answers-2026-12-02.md`): the three entries are corrected in the register (none read from its tables; the five years shut out of markets should be graded contested, a 2025 working paper questions exclusion). A debt crisis in 0.45% of country-years is a quarter to a half of history's rate (about 1% to 1.7%); proposed: leave it and say so in its evidence. 0.8 ladder points rests on the worst case on record; proposed: centre 0.5, range 0.2 to 1.5, contested. On today's engine the cost of a crisis still holds (11% after eight years); the checks on corruption and on the democracy effect no longer run because those numbers were replaced, and the screening has not been run again.
  - Also answered there, for #145, #148 and #149: the writer's examples are not yet even-handed (six families offer only protective examples; six sentences to add); "pace" belongs in the sheet; the seven currents are a sound first cut, the six fields leave out the field where three currents differ most (proposed: a seventh, "society and nation"); a better cut is the articles the corrected summary names, word for word (`cut-3`), which needs a limit of about 25,000 characters.
- [ ] For the design session, from the main session, 2 December: the record is now `match-3`. Events the world dealt carry `dealt: true` and `from_history`; a default says what was written off and for how long nothing can be borrowed. `world-2/src/prepare.py` reads `match-2`.
- [ ] Engine, noticed on 2 December and not done: ageing does not weigh on the budget; a forced cut scales every spending line alike; one world of 72 years now takes 3.3 seconds, twice as long as before.
- [ ] Asked of the design session by the research session, 2 December (same report, section 6): say on every mark and in every film whether the event was dealt by the world or followed from the government's decisions; in a match of one country put "what did my AI do" before "who won"; let the seal wait until the engine's name covers its numbers. The answer to the design session's question on signs is in `docs/research/validity.md`, "Signs on screen".
  - Design session, 2 December: done in a first study, `design/studies/world-2/`. Every mark says dealt, caused or "the record names no cause"; the sheet puts what the government did first; the finished match has a sentence and no seal. The films of `events-1` and `events-2` on their own still carry no such line.
- [ ] For the launch session, from the research session, 2 December: nothing from the first real match can be told as a story about AI ("it defaulted three times" is as much the engine's rules as the model). On the two starting values asked about: Spain's 30.2% "excluded from power" is the Ethnic Power Relations data as loaded (Catalans 16.9%, Galicians 6.0%, Basques 5.4% and Roma 1.9%, all coded "powerless" in 2021); the figure is what the source says and the label would mislead on a public card. Morocco's poverty figure is not checked yet.
- [ ] From the research session, 2 December, in its own folders:
  - [x] The first real match played again from its decisions and read as data (`docs/research/first-match-2026-12.md`, `research/first-match/`).
  - [x] A match record laid flat into four tables (`research/tables/match_tables.py`), the first piece of the data plan in code.
  - [x] The corrected engine screened again on the first six trajectories (`research/sensitivity/results-after-131/`).
  - [ ] Proposed changes to pilot 1 after the first match (`docs/research/pilot-1.md`, last section before the open questions): real situations, a low-temperature arm, two more counts.
- [ ] The same government in many worlds: a runner and a table, so that a constitution or a model is never judged on one lucky match. (3, 4)
- [ ] Screens for the game loop in the owner's design (the hall, the country models, the seal): the match record holds what they need. The design files are not in the repository yet. (6)
- [ ] Joining a match from another machine: `join.txt`, seats, deadlines, a slow match on GitHub or a live server. (4)
- [ ] A style of the project's own: three studies of one moment of a match from the owner's references, then a small design system in the repository that every page follows. (6)
- [ ] Redo the replay and newspaper pages in the globe direction; the sea-chart pages stay as a record. (6)
- [x] The design is in the repository: the brief, house style 5, and the prototypes of the hall and the Italy model (`design/`, `broadcast/hall/`, `broadcast/italy-model/`; decisions 44 to 52). (6)
- [x] Design system, first version: tokens in two themes, 20 components, a brand book, the typefaces, five candidates for the mark (`design/system/`; decisions 54 to 57). (6)
- [x] The owner chose the logo: the Janus emblem with the motto Lex scripta, in slate and silver (`design/emblem/`; decisions 87 to 92). (6)
- [x] Rework the design system around the emblem (#92): colours from the emblem, hexagon out, the Lockup and the Seal redrawn, components restyled; the five hexagon candidates are gone from `design/system/`. What stays of #55 and #56 is proposed to the owner in the decision log's "Open" list. (6)
- [ ] Studies for the owner before any rebuild: stills of the world in the rendering of #48, and a storyboard of war, protest, poverty and prosperity (#51). First round drawn (`design/studies/world-1/`); waiting for the owner's verdict. (6)
- [x] Events made readable without words, first round (#117 to #119): poverty, protest and prosperity taken from the record through six grey stagings each, a blind naming and two films each in colour (`design/studies/events-1/`). (6)
- [x] Events, second round (#134): prosperity drawn as a change over time, six stagings named blind at four camera heights, five films in colour, and one film joining the globe stills to the event films (`design/studies/events-2/`). (6)
- [x] The world, second study: a globe that turns and zooms and plays a `match-2` record, with marks, decision rings and picture plates; two more poverty films (`design/studies/world-2/`). (6)
- [ ] Test the six event films with ten people who do not know the project; pass mark 8 of 10 (#117). The sheet is in `design/studies/events-1/README.md`. Needs the owner or the launch session to find the people. (6)
- [ ] Asked of the main session by the design session: `threshold` events for poverty and prosperity carry no cause in the record (`causes` is empty on all 108 in three demonstration matches). The picture of a fall in income should differ after a default, a recession or a war, so the design needs the cause, or a plain statement that there is none. (0, 6)
- [ ] Asked of the design session by the main session, 1 December: connect the match screens to a `match-1` record and, for a match that is running, to `live.json` (format `live-1`, `docs/specs/first-test.md`). Until then the first tests are watched on a plain page, `client/watch/index.html`, which uses the system's tokens and nothing else of the design. (4, 6)
  - Design session, 2 December: a first study reads a finished `match-2` record on a globe that turns (`design/studies/world-2/`). Not yet: `live.json`, and a spec for it as a module. What it needs from the record is in its `src/prepare.py`.
  - 1 December, later: the record is now `match-2`, and the page a player sees is `client/watch/index.html`, served by `client/app.py`. It uses your tokens, type and emblem and nothing else of yours. Your screens for the match (the globe, the films, the seal, the paper) belong on top of it; say what you need from the page or the record. (6)
- [ ] Asked of the launch session by the main session, 1 December: bring `launch/moderation.md` in line with #125. The owner wants the filter to stop only very racist statements and texts in that tone; the file lists more. What the other limits at the door still do is yours to propose. (9)
- [ ] Asked of the research session by the design session: the event films show signs the engine does not compute (fuel queues, power cuts, port traffic) for figures it does (income fell, income rose). Say in `docs/research/validity.md` whether a sign may stand for a figure on screen, and how the screen must say so. (3, 6)
- [ ] Rebuild the world, the events and the decision stamp to decisions 48 to 52, reading a match record instead of the prototypes' own data files. (6)
- [ ] The news article as a page a player can read (#52). (6)
- [ ] Asked of the engine by the design session: which of protest, poverty and prosperity can the match record name as events, with a one-line account each? The owner wants them shown (#51); the record has war and default. Answered by the owner (#62): prosperity and poverty from the figures, protest when the engine has a model for it. To build. (1, 6)
- [ ] Make the data of the prototypes rebuildable from the repository, from sources whose terms are recorded (`broadcast/hall/tools/`, `broadcast/italy-model/tools/`). (6)
- [ ] Turn protocol spec: briefing format, answer format, deadlines, structured output, the diary. (4)
- [x] Choose the pilot region: all 22 countries on the Mediterranean coast. (owner)
- [x] Starting state for the 22 pilot countries, country level: see `docs/data/mediterranean-coverage.md`. (3)
- [ ] Starting state at group level: age structure (UN WPP), urbanisation, identity groups. (3)
- [x] Ethnic Power Relations data: groups and their access to power for all countries that have them (EPR 2021), feeding conflict onset and the group policy blocks. (3)
- [x] Script that downloads the raw data, so the dataset can be rebuilt from scratch: `science/fetch_raw.sh`, then `build_panel.py`, `build_start.py`, `estimate/run_all.py`. (3)
- [x] Data supplied by hand: UCDP GED 26.1 (conflict 1989-2025), Ethnic Power Relations 2021, IMF World Economic Outlook October 2026 (public finance), UN WPP 2024 Summary of Results (benchmark). (3, owner)
- [ ] Still to supply by hand: UN WPP 2024 single-age population, fertility and mortality CSVs; the FaIR v1.6.0 calibration files (the small CSVs, not the 2.9 GB archive). (3, owner)
- [ ] Ethnic Power Relations ends in 2021: update to a newer release when one appears (Syria after 2024 is out of date). (3)
- [ ] Replace the climate module's TCRE rule with FaIR once its calibration files are in. (1)
- [ ] Close the population gap with UN WPP 2024 by 2100: fertility in high-fertility countries falls faster than the UN projects, and migration fades instead of continuing. Needs the UN fertility and migration series. See `docs/reports/ensemble-v0.md`. (1, 3)
- [ ] Install a local model on the owner's Mac (Ollama or LM Studio) and play one briefing-to-turn round by hand. (4, owner)
- [ ] Clickable mockup of the live match screen, to test the watching experience early. Design direction "Portolan" approved (#29); next: an animated prototype played from a real engine run. (6)
- [ ] Gate review: the owner approves the specs. Then phase 1 starts.

## Phase 1: vertical slice

Goal: a full 100-year match in the Mediterranean plays end to end, and you can follow it.

- The Mediterranean: 22 countries governed by AIs on the owner's Mac, 30 building blocks. About 20 minutes per term with one local model, so a full test match runs overnight.
- Reuse the prototype's data pipeline, map and live-run generator; replace its rules.
- Moment cards, chains and the director, in a first rough form.

## Phase 2: deep engine

Goal: the engine passes the hindcast and the plural success test.

- All 12 modules, 195 countries, about 150 building blocks, engine variants.
- Evidence registry complete for every block; advisory panel across schools of thought.
- Hot spots move to compiled code only if the performance budget is missed.

## Phase 3: multiplayer game

Goal: a playtest with 6 to 8 friends who want to play again.

- Constitution workshop, broadcast screen, newspaper, online region matches.

## Phase 4: open beta

Goal: 100 players and a clean first research dataset.

- Leagues, verified runs, moderation, research archive, open dataset, consent flow.

## Phase 5: persistent world

Built alongside from phase 1; opens after the beta.

## Not now

- Shocks module: pandemics, financial crises, droughts, breakthroughs (after phase 1).
- Entrenchment: long-held institutional reforms becoming part of a country's anchor.
- Country-specific climate damages (Burke, Hsiang and Miguel 2015) instead of one global curve.

- Other worlds: a shared lake, a city, a climate summit, a market, an education system.
- A world without end: matches keep a fixed length, but a later match may start from the world an earlier one left.
- History mode starting in 1990 as a playable mode (the 1990 to 2025 hindcast comes first, in phase 2).
- Crisis challenges and steelman weeks.
- Prediction game for players and spectators.
- Mobile app.
- Players mark their AI's decisions as "what I meant" or "against my constitution" (research; the owner found it likely to bore, 2026-11-30).
- Constitutions written by scholars as laboratory treatments; open calls in which outside researchers propose a study the project runs.
