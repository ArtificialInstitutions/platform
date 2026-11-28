# Match newspaper

Status: draft, prototype built ahead of approval · Date: 2026-11-28 · Workstream: 6

## Purpose

A match runs for a century and produces hundreds of events. The newspaper is how a spectator, a player or a researcher follows it: one edition per four-year term, saying what governments did and what happened. Because it will be read as the account of the match, it must not be able to invent, to take sides, or to tell an AI anything a government could not know.

## Inputs and outputs

- **In:** the event log of the term (decisions, policy changes, wars, defaults, recessions, warming lines, the civil service's receipts); yearly figures for the match's countries; world totals; how often each kind of event happens in worlds without governments.
- **Out:** an edition: a list of articles, each with a section, a headline, sentences, a news value, the ids of the events it rests on and every number it printed.
- Code: `engine/src/world_engine/newspaper.py`; tests in `engine/tests/test_newspaper.py`; a demonstration in `engine/scripts/demo_match.py`.

## How it works

**Written by rule.** Every sentence is a fixed template filled with numbers from the log or the state. No language model writes the live paper. A test checks that no number appears in an article that is not among its recorded facts; while building the prototype it failed three times, each time on a real defect in the generator or in the check.

**One template for everyone.** The same event reads the same for every country; only names and numbers differ (tested). Rises and falls are reported by one rule: the figures column always gives the largest rise and the largest fall, never one alone. No adjectives of judgement.

**Only what could be observed.** The live paper prints what a newspaper in that world could know. It never prints the engine's parameters, the chance an event had, or what would have happened otherwise: AIs must not learn the engine from the paper, and spectators must not mistake a model's counterfactual for a fact. A research edition, written after a match from twin worlds, carries those.

**The front page is computed.** An event's news value is its surprise in bits: minus the base-2 logarithm of how often that kind of event happens per country and year in worlds without governments. Measured in 8 such worlds: a war starting 7.3 bits, a default 9.2, a world recession 4.6, a shift of democracy about 4.4. Decisions are ranked separately, by how far they move each policy across its range. The rule is published with the paper.

**Two things the raw log would get wrong.**
- A country near the middle of the democracy scale crosses 0.5 back and forth: one century of one world logged 423 such crossings. The paper reports a shift only when the index moved by 0.1 or more over the term, the size V-Dem's Episodes of Regime Transformation uses for a manifest episode.
- A "civil war" in the engine is a year above 1,000 battle deaths. When it "ends", deaths have fallen below that line. The paper says "fighting subsides" and adds that this is not a peace agreement.

## Evidence

- News values as a computable property rather than an editor's taste: Galtung and Ruge (1965) list the factors that make an event news, among them how unexpected and how large it is; Harcup and O'Neill (2017) revise the list. Surprisal is our formalisation of "unexpected"; using it alone is a design choice. Both sources found, claims from memory.
- Framing: the same facts presented in different words lead readers to different judgements (Entman 1993; found, claim from memory). Hence one template for every country.
- The 0.1 threshold: V-Dem ERT's default `cum_incl = 0.1` (checked in the ERT package documentation, 2026-11-28).

## Test against reality

- No number without a source (tested on every article of a played match).
- Every policy change in the log is reported (tested).
- Identical events read identically across countries (tested).
- Still to do: readers. Give the same match to people as the log, as this paper and as a model-written summary, and test what they understand and whether they judge governments differently.

## Open questions

1. May a language model rewrite the paper to read better? Proposed: only as a paraphrase of the rule-written text, accepted when every number and name in it matches the original, with the rule-written text kept as the record. (owner)
2. Do AI governments receive the paper? It would be a shared source of information between players, and a path for one AI's words to reach another. Proposed: not in the first studies; later as a research condition. (owner)
3. Should the engine's own event names change (`civil_war_end`, the democracy threshold) so that nobody downstream repeats the two mistakes above? Proposed: yes. (owner)
4. The name. The prototype's masthead says "The Record". (owner)
