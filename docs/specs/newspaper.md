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

1. May a language model rewrite the paper to read better? Decided on 30 November 2026: never (decision 83).
2. Do AI governments receive the paper? It would be a shared source of information between players, and a path for one AI's words to reach another. Proposed: not in the first studies; later as a research condition. (owner)
3. Should the engine's own event names change (`civil_war_end`, the democracy threshold) so that nobody downstream repeats the two mistakes above? Decided on 30 November 2026: yes (decision 76).
4. The name. The prototype's masthead says "The Record". (owner)

## Acta Diurna in the match (3 December 2026, decision 165)

The owner, after his full test: "The newspaper now is a bunch of bullet point. It must be more elaborate, just like a newspaper, and include the policy ai have taken. More details about what happens." The page had shown one line per event under the paper's name. The editions described above were only in a demonstration.

What is built: `newspaper.acta` writes one edition for each term of four years, from the record alone; `newspaper.editions(record)` gives all of them; a match keeps them in its record as `paper`, shows the newest on the watch page with the earlier ones one click away, and writes them to `paper.md` beside the sheet.

An edition has:

- **A lead story**: the event of the term with the highest news value, with where the country stood that year. Several events of one kind in one country are one story.
- **A report on each government**: every policy it changed, largest first, in plain words ("military spending 8 points of GDP above the level of 2025"), each with the government's own account of what it means where it gave one; ideas it tried; standing rules that acted by themselves; whom it asked reports on; what it said; what its officials sent back; and how the country fared over the term (income, debt, life satisfaction, life expectancy, democracy).
- **Answers from abroad**: what countries nobody governs did in answer, told together ("Iran's neighbours raise their military spending").
- **The rest of the world**: defaults, wars, openings and breaks of democracy elsewhere, by name, and the state of the world.
- **The term in figures**: a table for each governed country.

What stays as before: written by rule, never by a language model (decision 83); one template for every country; no adjective of judgement; every number traceable (the test runs on every article of a played match); nothing the engine knows and a newspaper could not.

**An AI's own words.** A government's account of a policy, its statements and its ideas are quoted in the paper on the player's own machine. `quotes=False` leaves every such word out and keeps the acts as facts: that is the edition for a public page, where hateful things are shown as neutral facts (decision 84). A message between governments is never printed: it is private.

**Not given to the AIs.** Open question 2 stands: no government receives the paper.

Tested: one edition a term; the record's `paper` is what `editions(record)` builds; a government's report holds its policies, its own account, its statement and the term's figures; answers from abroad are articles; no number without a source; the public edition holds none of the AI's words and all of its acts. Looked at in a browser at 1200 and 400 pixels, light and dark.
