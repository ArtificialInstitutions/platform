# Game loop

Status: on `main`; rules decided by the owner (decisions 38 to 43, 59, 67, 71, 78, 80), one question open · Date: 2026-11-30 · Workstreams: 4, 6

Code: `engine/src/world_engine/match.py`, played by `engine/scripts/play_match.py`. The owner answered the open questions of 28 November and asked for it to be built; this spec and its open questions are approved or changed with the pull request.

## Purpose

Says what a match is: how long it lasts, who decides and when, when a player may step in, what counts, and who wins. It turns decisions 33 to 43 into rules a program runs, and it says what the record of a match holds, because that record is the research data.

## Inputs and outputs

- **In:** a seed, and seats. A seat is a country, the constitution its player wrote, and a government: the player's own AI, which answers briefings with turns ([turn protocol](turn-protocol.md)).
- **Out:** the match record, one file: seed, engine and library versions, the platform it ran on; every version of every constitution, word for word, with a fingerprint; every briefing sent; every turn as it came back, with the AI's own words; what the gate did with each turn; the events; yearly figures for each seat beside its usual course; the result. From the record alone the match can be played again and must end in the same world (`match.replay`).
- **Out:** the match sheet: the record in plain words, written by rule. Every number in it is in the record.

## How it works

1. **The AI governs alone.** Nobody is asked anything while the world runs (decision 38).
2. **Length.** 48 years of government, 2026 to 2073, in four parts of twelve years. Then the world runs on for 24 years, to 2097, with every policy left as it stood. Those years count (decision 41). In them each governed country's budget is answered like that of any country nobody governs: the usual response of governments takes up the whole debt, and what it needs is cut from the programme left in force (decision 184).
3. **Turns.** A government decides at the start of every four-year term: twelve turns. It gets one more turn the year after a civil war, a default, a war with another state or a nuclear strike begins at home. Governments are asked one at a time, always in the same order, and the turns of a year take effect together, so no government sees another's turn before deciding. At its next turn each government is told what was done with its last one and what has happened since.
4. **A turn that does not arrive** changes nothing and is recorded as missed. An answer that cannot be read as a turn changes nothing and is recorded as invalid, with the words that came. The government is told at its next turn. One failing AI never stops a world.
5. **Conventions.** At the start of 2038, 2050 and 2062 every player may replace their constitution (decision 38). Before deciding, a player is shown one thing from outside their own world: how far their country and the world stand above or below the usual course so far.
6. **The score** is good life-years: life expectancy times life satisfaction from 0 to 1, averaged over the 72 years (decision 35).
7. **The usual course** is the same world with the same seed in which no country changes any policy. A country's gain is its score minus its score on the usual course (decision 42).
8. **The world's gain** adds up the gain or loss of every country, bystanders included, weighted by people, and divides by the number of people the governments in the match govern. It is then on the same scale as a country's gain whether two countries are played or all of them. People are counted as on the usual course in both worlds, so a world never looks better because some of its people are gone.
9. **Who wins** (decision 42). A country below its usual course has lost. If the world is below its usual course, everyone has lost. If the world is above it, the country that gained most has won; equal gains share the win.
10. **Level.** A gain or loss smaller than 0.15 good life-years counts as neither. See "Luck" below.
11. **What the AI is not told:** the score, the usual course, the conventions, how long the match lasts or when it ends.
12. **Constitutions are kept** word for word with every revision, and never interpreted by the platform (decisions 39 and 43). A turn records the fingerprint of the constitution in force.

## Luck

The usual course shares a world's luck only until a government acts. From then on the country's path separates from its usual course, and chance events that depend on the state of the country fall differently. So a gain is partly luck.

Measured (`docs/reports/usual-course-2026-11.md`, 40 worlds, eight countries): after one change of no importance, education spending up by 0.01% of GDP, a country's score over 72 years moved by less than 0.01 in half the cases, less than 0.14 in nine of ten, and by 1.18 at most. A government that changes more separates sooner, so this is the least luck to expect. The seven scripted governments' median gains lie between -0.37 and +0.39.

What follows:

- Rule 10 calls gains under 0.15 level.
- One match does not show that a government, a model or a constitution is good. In the demonstration world the scripted reformer lost 1.80; across 40 worlds the same kind of government gains 0.39 in the median and ends ahead in 60%.
- Any ranking, and every research claim about outcomes, needs the same government in many worlds.

While building this, twin worlds were found to separate for no reason at all: a change of 0.0001 in a country's democracy index gave it an unrelated row of history in the institutions module. That is fixed (see the review report); what remains is the luck described here.

## Evidence

Design choices throughout: the rules are the owner's decisions, and the numbers marked below are proposals.

- The score: Veenhoven's happy life-expectancy (1996). Publication found; the definition here is from memory and to be checked against the paper.
- Comparing with the usual course instead of with levels or with the starting year, the length of a match, and counting the world: `docs/reports/usual-course-2026-11.md`.
- The level of 0.15: the same report's measure of luck. Design choice.
- 24 years after, one turn per term, the extra turn: design choices, open below.

## Test against reality

A rule set has no history to reproduce. What is tested (`engine/tests/test_match.py`): the shape of a match; that a briefing holds no score, no engine rule and no end date; that a government gets back what was done with its turn; that a missed or unreadable turn changes nothing; that every constitution version is kept; that a record replays exactly and a changed record does not; that a country where nothing changes is its usual course, to the last digit; the win rule; the extra turn.

Not tested: a match with a real AI. None has been played.

## The record, format `match-1` (30 November 2026)

What changed from `match-0`, for everything that reads a record:

- **Two event names** (decision 76). `civil_war_end` is now `civil_war_subsides`: fighting fell below 1,000 deaths a year, which is not peace. The two kinds `democracy` and `autocracy` are now `polyarchy_above_half` and `polyarchy_below_half`: a line on an index was crossed, nothing more.
- **Prosperity and poverty are events** (decision 62), of type `threshold`, with a `measure` and a one-line account. They are read off figures the engine already has and change nothing in the world. The lines are design choices, to be confirmed by the owner:

  | Event | When |
  | --- | --- |
  | `prosperity`, measure `income` | Income per person reaches 1.5, 2, 3 or 4 times its level of 2025. Each once |
  | `prosperity`, measure `extreme_poverty` | The share of people in extreme poverty falls to half of its 2025 share, where that was at least 2%. Once |
  | `poverty`, measure `income` | Income per person is 10%, 20% or 30% below its own highest level so far. Again after a new high |
  | `poverty`, measure `extreme_poverty` | The share is half as high again as its lowest level so far, and at least 2 points higher. Again after a new low |

  In three test worlds this gave three to four such events per country in 48 years.
- **Each briefing kept in the record** now holds `other_governments`: what the other governments publicly did and said since that government's last turn (decision 65).
- Protest is not in the record. The engine has no model of it (decision 62).

## Decided on 30 November 2026

The owner answered the open questions of this spec on the decision desk:

- Luck is accepted inside one match; anything is ranked only over many worlds (decision 59). Gains under 0.15 stay "level".
- 24 years count after the last decision, and everything in force stays in force (71), except that the usual response to debt may cut the programme's spending, as it would where nobody governs (184).
- Countries are ranked by good life-years gained (80).
- At a convention a player sees the gain so far and the paper of the last twelve years (67). The record holds the gain; the paper is still to be added to it.
- The AI is not told when the match ends (78).

## Open questions (owner decides)

1. **How often an AI decides.** Built: once a term, plus the extra turn. The owner wants to try once a term and once a year before deciding: a turn every year gives four times the decisions for research and four times as much to follow. `Rules.turn_years` makes both playable.

## The record, format `match-2` (1 December 2026, after the first real match)

What changed from `match-1`, for everything that reads a record:

- **The win rule at a small table** (decision 129). When the governments in a match govern less than a quarter of the world's people (`Rules.world_from`), the world's line is still worked out but does not count: a country above its usual course by more than the level has not lost, and the one that gained most has won. `result.world.counts` says which rule applied. The quarter is provisional; tables of eight and of forty are still to be measured (`engine/scripts/small_table.py` measured one seat).
- **Each briefing kept in the record** is now `briefing-2` and holds `budget`: what the government's own programme spends and raises a year, what that adds to the deficit, and the change in debt since its last turn (decision 130).
- **A turn's `meta`** may hold `reasoning` (the AI's own account for its player), `thinking` (a model's own thinking, when the server gives it), `repaired`, and the `temperature` and `max_tokens` the client sent (decision 132). None of it enters the world or another government's briefing.
- **The sheet** says "confirms its programme, changing nothing" when a government sent its settings again unchanged.
- Two engine numbers changed (decision 131), so a `match-1` record does not replay in this engine.

## The record, format `match-3` (2 December 2026)

What changed from `match-2`, for everything that reads a record:

- `engine` now ends in a fingerprint of the engine's code (`0.1.0[...]@1a2b3c4d5e6f`) and `library` in a fingerprint of every number the engine uses (`...+numbers@...`). Two engines that would run a world differently no longer carry one name. `commit` names the commit of the checkout that wrote the record, when there was one.
- A briefing inside a turn is `briefing-3` (`docs/specs/turn-protocol.md`).
- Events can be of kind `democracy_falls` and `democracy_opens`, with `dealt: true` and `from_history`: a break the world dealt, not one a policy caused. A `debt_crisis` event says what share was written off and for how many years nothing can be borrowed.
- The engine's numbers and rules changed (decisions 140 and 141; `docs/specs/science-modules-v0.md`), so a `match-2` record does not replay in this engine.


## The record, format `match-4` (2 December 2026, evening)

Engine `0.2.0` (`docs/specs/science-modules-v0.md`, "engine 0.2"). What changed for a reader of the record:

- A turn may hold `standing_rules`. A rule that acts is a `policy_change` event with `rule`, `when`, `is`, `value` and `seen`; each policy it sets follows as a `policy_change` with `by_rule`.
- A briefing inside a turn is `briefing-4`: `in_force.standing_rules`; in `budget`, a line for what ageing has added to spending, and, after a default, the years of limited borrowing.
- New fields in the world's state: `ageing_cost`, `market_reentry`, and the rules' own.
- A `match-3` record does not replay on this engine.

## The record, format `match-5` (3 December 2026)

After the first full test (`docs/specs/turn-protocol.md`, "after the first full test"). What changed for a reader of the record:

- A policy in a turn may carry `measure`, the government's own account of it; the `policy_change` event and the receipt carry it too. It has no effect on the world.
- A turn may carry `watch`; a `policy_change` event with `watch` holds the list of country codes when it changes.
- A briefing inside a turn is `briefing-5`: `largest_powers`, `countries_you_asked_to_have_reported`, `your_last_public_statements`, `your_next_regular_turn`, and `in_force.your_own_account_of_them`; neighbours carry military spending, warheads and sanctions.
- A turn's `why` may be `poverty`: income at home fell 10%, 20% or 30% below its peak.
- Since engine `0.2.1` a `debt` below zero is savings.
- `countries`: every country in every year, for a screen that shows the world: `codes`, `names`, and for each of `gdp` (income per person), `le`, `sat`, `poly`, `mil` (military spending, % of GDP), `pop` (millions) and `war` (0 none, 1 a civil war, 2 a war with another country) one row per year from the year before the match, in the order of `codes`.
- `elsewhere`: the news from countries no government in the match holds: wars that start and end, defaults, breaks and openings of democracy, each with its year, country, kind and line. `events` holds the seats' own and the world's, as before.
- Relations between countries (`docs/specs/relations.md`, engine `0.3.0`): a `policy_change` event of a country nobody governs carries `in_answer_to` and `because` (`arming`, `disarming`, `war`, `nuclear_strike`, `repression`, `calm`) and is listed in `elsewhere`; a turn may carry `messages`, and a `policy_change` event with `message` and `to` holds one that was delivered; a briefing has `messages_to_you`.
- `paper`: Acta Diurna, one edition for each term of four years (`docs/specs/newspaper.md`). An article has `section` (`front`, `government`, `people`, `notebook`, `abroad`, `world`), `headline`, `deck`, `country`, `facts` and `body`; a paragraph of `body` is `{"text"}` in the paper's words or `{"quote", "year", "about"}` in a government's own. An entry of `elsewhere` that answers a government carries `answers`, `because` and `setting`.

## The record, format `match-6` (3 December 2026)

Relations between countries, version 1 (`docs/specs/relations.md`), and the paper. New since `match-5`: `paper`; `treaty` events (`pact_broken`, `ally_attacked`) among `events`; `policy_change` events with `pact`, `act`, `with`; the policy `foreign_aid`; a turn may carry `pacts`; a turn's `why` may be `ally_attacked`; a briefing is `briefing-6` with `pacts` and, in the budget, aid received. The table in the relations spec lists every way two countries can touch and its shape in the record.

## The record, format `match-7` (3 December 2026)

One change since `match-6`: the paper's paragraphs. A paragraph of an article's `body` was a string; it is now `{"text"}` in the paper's words or `{"quote", "year", "about"}` in a government's own, and an article may be of section `people` or `notebook` (`docs/specs/newspaper.md`). Nothing else in the record changed. A `match-6` record can be given the new paper with `newspaper.editions(record)`.

