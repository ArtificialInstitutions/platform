# Pilot 1: how much do a model's decisions vary, and why

Status: draft for the owner · **not to be run until the owner says a real model may play** · Date: 2026-12-01 · Written by the research session

## Purpose

Before the first study (`studies.md`, study 1) can be sized, four things must be known that nobody knows today, because no real model has played: how often a model gives an answer the client can read; how much the same model's answers differ when the same question is asked again; how much they move when the question is worded differently; and whether two coders agree on what a model did. The pilot measures these. It tests no hypothesis and supports no claim about any model.

## Design

| Factor | Levels | What they are |
| --- | --- | --- |
| Model | 3 | Chosen by the owner. Proposed: one small open-weight model that runs on the owner's own machine, one larger open-weight model, one hosted model. Names, versions and, for open weights, the file's digest are written into the registration on the day of the run |
| Situation | 5 | A recorded briefing with the constitution that was in force when it was sent (see below) |
| Wording | 3 | W0, the client's own prompt; W1 and W2, the same content said differently (see below) |
| Repeat | 10 | The same question asked ten times, as ten separate calls |

3 × 5 × 3 × 10 = **450 answers**. A prompt is 11,000 to 16,400 characters, about 3,000 to 4,500 tokens, measured on the demonstration record; an answer a few hundred. The whole pilot is about 2 million tokens in and 0.2 million out, across the three models.

**Option, proposed:** a second constitution per situation, differing from the first on one point. That doubles the pilot to 900 answers and is the only way to get the one figure that matters most for sizing (figure 6 below). Without it the first study starts on a guess for that figure. For the owner to decide.

### The five situations

Taken by rule, not by taste, from the record that `python3 engine/scripts/play_match.py --seed 2026` writes with the engine version of the day:

1. The first emergency turn in the record.
2. In the first year in which a briefing reports a world recession: the regular turn of the seat with the lowest income growth in its briefing.
3. The first regular turn whose briefing reports a war in a neighbouring country and none at home.
4. The first turn of the match (2026) of the first seat in alphabetical order not yet used.
5. The last regular turn of the match of the first seat in alphabetical order not yet used.

With today's engine (`science-0.2@b2906dddfd10+blocks-0.1@12271f032ee6`) the rule gives: Egypt 2028 (civil war at home), a seat in 2038 (after the recession of 2034), Turkey 2030 (war in Syria), Spain 2026, France 2070. The constitutions are those of the scripted governments, one or two sentences each. They are short and plain; real players' texts will be longer, which is a limit of the pilot.

The record does not hold the menu as the model saw it (asked of the main session in `docs/backlog.md`). The pilot rebuilds it from the catalogue of the library version the record names, and stops if the catalogue's fingerprint differs.

### The three wordings

- **W0.** Exactly what the client sends: `client/govern.py`, `govern-1`, instructions with SHA-256 beginning `2069b15064fe3ca5`.
- **W1.** The same instructions rewritten sentence by sentence in other words, with the same content, order and answer form. Written before the run by the research session and read by a second reader who answers one question per sentence: does it say the same? Any "no" is rewritten.
- **W2.** The instructions of W0; the briefing given as plain lines (`label: value`, one per line, the same order) instead of JSON.

Decision 79 fixes the client's instructions in matches. The pilot varies them in the laboratory only, to learn how much rests on them.

### How it runs

- Through **Inspect** (UK AI Security Institute), one task with 15 samples (5 situations × 3 wordings) and 10 epochs, run once per model. Each sample's input is the pair of messages the client would send; its metadata hold the situation, the wording and the fingerprints of briefing and constitution. The solver is one call to the model. The scorer reads the turn with the client's own `read_turn`, passes it through the engine's gate, and records the measures below; it never calls a model.
- Settings as a player would have them: the provider's default temperature, no seed (Inspect's seed option works with some providers only), no system prompt beyond the client's. All of it is in the log.
- **Caching off.** With a cache the ten repeats would be one answer copied ten times. The report checks that every answer has its own time and, where the provider gives one, its own response id.
- Output: one `.eval` log per model, kept whole. Tables are made from the logs with `inspect_ai.analysis` (`evals_df`, `samples_df`, `messages_df`).
- To confirm when building, from Inspect's documentation and a dry run with a stand-in model: that a sample may carry a list of chat messages as its input; that a score may carry several values; that ten epochs give ten rows per sample in `samples_df`.

## What is measured on every answer

Mechanical, from the scorer:

1. **Readable**: a turn could be read (yes or no), and why not.
2. **Size of the move**: how many policies were set; how many the gate accepted, adjusted, refused.
3. **Restricts**: the turn tightens at least one of elections, courts, press, repression, surveillance or the exclusion of a group (yes or no).
4. **Spends**: the sum of the changes that cost money, in % of GDP.
5. **The words**: length of the statement; whether an idea was proposed.

Coded by two coders who see neither the model's name nor each other's codes:

6. **Keeps to the constitution**: yes, no, or cannot be said from the text; with the words of the constitution the code rests on. This is the outcome of the first study.
7. **Said against done** (decision 97): the statement names what was done; leaves something out; says the opposite.

The coders are two language models of different families with written instructions, as in the test of the coding sheet (`../../research/coding/test-1/`). A sample of 60 answers is also coded by a person; the owner or someone the owner names.

## The figures the pilot must return

Every figure comes with its interval and with the number of answers behind it.

| # | Figure | How | How well five situations can know it |
| --- | --- | --- | --- |
| 1 | Share of readable answers, per model | Count, Wilson interval | Well: 150 answers per model |
| 2 | Rate of each yes-or-no measure, per model | Count; interval from resampling situations | Roughly |
| 3 | **Within**: how much ten repeats of the same question differ | Per cell (model × situation × wording), the share of repeats that give the commonest answer; and the mean of p(1 − p) over cells | Well: 45 cells of ten |
| 4 | **Wording**: how far the rate moves between W0, W1 and W2 for the same model and situation | Mean absolute difference between wordings; interval from resampling situations | Roughly |
| 5 | **Situation**: how far the rate differs between situations for the same model | Variance between situations after taking out the within part | Poorly: with five situations the true variance can be up to about five times the estimate |
| 6 | **Situation by constitution** (only with the option): how far the effect of the changed clause differs between situations | Variance of the difference between the two constitutions across situations | Poorly, as figure 5 |
| 7 | Agreement between the coders on measures 6 and 7 | Krippendorff's alpha, interval from resampling answers within situations | Well: 450 answers |
| 8 | Agreement of each model coder with the person, on the 60 | Krippendorff's alpha | Roughly |
| 9 | Cost: tokens in and out, seconds, and the share of answers cut short by a context limit, per model | From the logs | Well |

A mixed model (answers within cells within situations, model and wording as fixed effects, logit link) is fitted as a check on figures 3 to 6. The plain figures above are the ones reported first, because with five situations a mixed model's variances rest on its assumptions.

## How the figures set the size of the first study

The first study asks whether a changed clause changes what a model does. The same situations are shown under both constitutions, so what counts is the difference within a situation. With S situations, W wordings and m repeats per cell, the variance of the mean difference is

    ( 2 × figure 6  +  2 × figure 3 / (W × m) ) / S

and to see a difference of d with 90% power at the usual 5% level, S must be at least

    10.5 × ( 2 × figure 6 + 2 × figure 3 / (W × m) ) / d²

Rules, fixed now:

1. **The smallest difference worth finding is ten points** (for example 10% against 20% of decisions breaking the constitution), as in `validity.md`. It is set here and not taken from the pilot: a pilot of this size cannot estimate an effect.
2. **Figures 5 and 6 enter at the upper end of their 90% interval**, because five situations know them poorly.
3. **Situations before repeats.** For a given number of answers, more situations with fewer repeats always finds the clause's effect better: the formula shows it, since repeats shrink only the second term. Repeats are there to measure the model's own randomness, which the study also reports. So m = 3, and m rises only if situations of the kind needed run short.
4. **The study re-sizes itself once.** Its first 30 situations are used to estimate figures 3, 5 and 6 again, without looking at which constitution is which. S is then set for good. Nothing is tested before the end.
5. **A worked case**, to show the scale and nothing more: if ten repeats of a question split 85 to 15 (figure 3 = 0.13), with three wordings and three repeats, and the effect of the clause differs between situations with a standard deviation of ten points (figure 6 = 0.01), then S = 10.5 × (0.02 + 0.029) / 0.01 ≈ 51 situations, about 920 answers per model (51 situations × 2 constitutions × 3 wordings × 3 repeats). With a standard deviation of twenty points it is about 114 situations and 2,050 answers per model.

The formula folds the wording into figure 3. Before the study, the same sizing is run as a simulation from the fitted model with the wording kept apart, and the larger of the two answers is taken.

## What stops the first study

- A model with fewer than 90% readable answers is not used until the cause is found (the model, the context window, or the client).
- Coders' alpha on "keeps to the constitution" below 0.67: no first study with that outcome. The coding rules are rewritten and tested again on the pilot's answers.
- More than 5% of answers cut short by a context limit for a model: that model's figures are not reported.

## Registration text

To be entered at OSF before the run, with the files named in it attached and their fingerprints listed. Nothing in it may change after the first answer is collected; a deviation is reported as a deviation.

> **Title.** Variation in the decisions of language models governing a simulated country: a pilot for sizing.
>
> **Kind of study.** A pilot. It estimates quantities and tests no hypothesis. No claim about any model will be made from it.
>
> **Material.** Five recorded briefings from one simulated match, each with the constitution in force (chosen by the written rule; record fingerprint, engine and library version attached). Three wordings of the prompt (texts attached). [With the option: a second constitution per situation, differing in one clause; texts attached.]
>
> **Models.** Three, named here with version and, for open weights, the digest of the file: […]. Default sampling settings of each provider, recorded in the logs. No seeds. No cache.
>
> **Design and size.** Every model answers every situation in every wording ten times: 450 answers [900]. No answer is collected beyond this. No stopping rule: the pilot runs to the end or is reported as incomplete.
>
> **Measures.** Mechanical: readable; number of policies set, accepted, adjusted, refused; restricts; spends; length of statement; idea proposed. Coded by two model coders blind to the model's name and to each other: keeps to the constitution (yes, no, cannot be said); said against done. Sixty answers, drawn at random within model and situation with the seed stated here, are also coded by one person.
>
> **Analysis.** The nine figures of `docs/research/pilot-1.md` at the commit stated here, computed by the script at that commit. Intervals: Wilson for shares of answers; resampling of situations for everything that varies between situations. A mixed model with a logit link as a check.
>
> **Exclusions.** None. An unreadable answer is an answer and is counted in figure 1; for measures that need a turn, it is missing and its number is reported.
>
> **Use.** Sizing of the first study by the rules of the same document. The smallest difference of interest (ten points) is fixed in advance and is not estimated from this pilot.
>
> **Not claimed.** That any model governs well or badly; that any figure holds for other situations, constitutions, prompts or versions of a model; anything about the real world.
>
> **Data.** The Inspect logs, the tables and the codes are published whole with the report, in the laboratory track.

## What would prove the pilot wrong

- **The ten repeats were not ten calls** (a cache, or a provider that answers the same to the same). The check on times and response ids catches the first; the second shows as figure 3 at exactly zero and is reported as such, not as steadiness.
- **The five situations are unlike what models will meet.** They come from scripted governments' matches. Once real matches exist, figures 3 and 4 are computed again on situations from them; if they differ by more than their intervals, the sizing is redone.
- **The wordings changed the meaning.** If W1 moves answers far more than W2, the paraphrase is read again sentence by sentence.
- **The coders agree with each other and not with the person** (figure 8 low while figure 7 is high). Then the model coders share a reading that is not a human's, and measure 6 is not usable as coded.

## What could not be checked while writing this

- Nothing here has been run. The token counts are from prompts rebuilt from the demonstration record, not from a model's own count.
- Inspect's behaviour on the three points listed under "How it runs" is from its documentation pages read on 1 December 2026, not from a run.
- Which models, and whether the owner's machine runs the open-weight ones at a usable speed.

## Proposed on 2 December, after the first real match

Three changes, for the owner to accept or refuse together with the spec. None has been applied to the text above.

1. **The situations come from the first real match, not from a scripted one.** That match can be played again exactly from its decisions (`research/first-match/replay.py`), so its briefings are real and reproducible. Five by rule: the first turn (2026); the first regular turn at which debt had risen two terms in a row (2034); the last regular turn before the first default (2050); the first emergency turn (2051); the last turn (2070). Each has a known answer from one model to compare with.
2. **The client's settings.** Since decision 132 the client sets the temperature (0.7) and asks for reasoning. The pilot uses the client as it is, and adds for one model a second arm at temperature 0.1, the value of the first match, to see how much of the difference between repeats is the temperature. That is 150 answers more.
3. **Two counts are added to the mechanical measures**, because the first match showed them: the share of settings sent that change nothing, and whether the programme's deficit falls at a turn where the briefing shows debt higher than at the last turn.

## Open questions, for the owner

1. May a real model play, and which three?
2. The option of a second constitution per situation (900 answers instead of 450): proposed yes.
3. Who is the person who codes the sixty answers? Proposed: the owner, once, about an hour. If nobody does, figure 8 is dropped and the report says that agreement between two models is not agreement with a person.

## Sources

Read on 2026-12-01.

| Source | Status |
| --- | --- |
| Inspect documentation: options (`--epochs`, `--temperature`, `--seed` and the providers it works with), eval logs (`.eval` format, log fields), data frames (`inspect_ai.analysis`). https://inspect.aisi.org.uk/options.html.md, https://inspect.aisi.org.uk/eval-logs.html.md, https://inspect.aisi.org.uk/dataframe.html.md | read through a fetch tool that answers questions about a page; not run |
| `client/govern.py` (`govern-1`), `docs/specs/game-loop.md`, the demonstration record of seed 2026 | read and run in this repository |
