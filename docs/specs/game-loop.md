# Game loop

Status: draft, built as drafted at the owner's request · Date: 2026-11-29 · Workstreams: 4, 6

Code: `engine/src/world_engine/match.py`, played by `engine/scripts/play_match.py`. The owner answered the open questions of 28 November and asked for it to be built; this spec and its open questions are approved or changed with the pull request.

## Purpose

Says what a match is: how long it lasts, who decides and when, when a player may step in, what counts, and who wins. It turns decisions 33 to 43 into rules a program runs, and it says what the record of a match holds, because that record is the research data.

## Inputs and outputs

- **In:** a seed, and seats. A seat is a country, the constitution its player wrote, and a government: the player's own AI, which answers briefings with turns ([turn protocol](turn-protocol.md)).
- **Out:** the match record, one file: seed, engine and library versions, the platform it ran on; every version of every constitution, word for word, with a fingerprint; every briefing sent; every turn as it came back, with the AI's own words; what the gate did with each turn; the events; yearly figures for each seat beside its usual course; the result. From the record alone the match can be played again and must end in the same world (`match.replay`).
- **Out:** the match sheet: the record in plain words, written by rule. Every number in it is in the record.

## How it works

1. **The AI governs alone.** Nobody is asked anything while the world runs (decision 38).
2. **Length.** 48 years of government, 2026 to 2073, in four parts of twelve years. Then the world runs on for 24 years, to 2097, with every policy left as it stood. Those years count (decision 41).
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

## Open questions (owner decides)

1. **Luck in the verdict.** One match's winner is partly lucky. Options: (a) accept it, as in history, and never rank on one match; (b) call more gains level, for instance under 0.34, which luck alone stays below in 95% of cases; (c) play every match in several worlds at once, which multiplies each player's AI calls; (d) a league table that only counts governments played in many worlds. Proposed: (a) with (d).
2. **One turn per term, plus the extra turn.** Twelve decisions are easy to follow and cheap for a model on a laptop. A turn every year would be 48. Keep it?
3. **24 years after.** Long enough for schooling and debt to show, short of the years where the engine drifts from published forecasts. Right length?
4. **In the years after**, wars and emergency measures stay in force like any other policy. Keep, or end them?
5. **Absolute gain.** Countries are ranked by good life-years gained, not by percent. A poorer country has more room to gain. Keep?
6. **What a player sees at a convention.** Built: the gain so far for their country and the world. Also the newspaper?
7. **Not telling the AI when the match ends.** Built so, to avoid last-turn behaviour. It could also be an experimental arm.
