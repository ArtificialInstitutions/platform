# First test of the coding sheet: the plan, written before any coding

1 December 2026 · research session · asked for by the owner ("test it on ten real constitutions from Constitute, two independent coders, Krippendorff's alpha per question, drop or rewrite questions below 0.67")

## What is tested

`../codebook-v0.1.md`: Part 1 of the sheet in `docs/research/constitution-coding.md`, written out as 33 items with fixed codes. Part 2 (aim, order of aims, time, others, trust, form, doubt) is about instructions to an AI that governs alone. National constitutions do not contain such things, so Part 2 cannot be tested on them and is not tested here.

## The texts

- Constitute's English texts, as fetched through Constitute's own public service by a third party and kept as plain text: `github.com/darwinkronke/Constitution-Reader`, commit `67ec302` of 25 March 2026, 198 texts. The workspace cannot reach constituteproject.org itself, so the texts are a copy. Three of the ten drawn are compared with Constitute's own pages on one passage each; the result is in the report.
- The texts are not copied into this repository. `draw.json` holds the name, length and SHA-256 of each text used.
- Frame: the 198 texts, less three historic ones (Baden 1818, Bavaria 1808, Prussia 1919) and nine longer than 60,000 words, which a coder cannot be asked to read whole in one sitting. 186 remain. Leaving out the longest texts makes the test easier than the real task; this is a limit.
- Draw: ten, without replacement, seed 20261201 (`draw.py`).

## The coders

- Two language models of different families, not people: coder A is Claude Opus, coder B is Claude Sonnet. Each constitution is coded in a fresh session that holds the codebook and that one text and nothing else: no other constitution, no answers of the other coder, none of this repository.
- This measures whether the items can be applied the same way by two readers given only the codebook. It does not measure whether the answers are true, and two models from one maker may share blind spots that two people would not. A test with two people remains to be done.

## The analysis

1. Krippendorff's alpha for nominal codes, per item, two coders, ten texts. A 95% interval from 2,000 bootstrap resamples of the texts.
2. An item on which both coders give the same single code for all ten texts has no variation. Alpha is not defined there; such an item is reported with its raw agreement as "not tested: no variation in this sample", not as reliable.
3. One alpha over all decisions together (33 items by ten texts), with its interval. With ten texts the per-item figures are rough; this is the firmer number.
4. The same with codes merged into `yes` against everything else, to see whether disagreement comes from telling `no`, `silent` and `na` apart.
5. Rule set by the owner: an item with alpha below 0.67 is dropped or rewritten. Ten texts cannot tell 0.6 from 0.8, so the report also gives, for each item, whether its interval lies wholly above 0.67, wholly below, or across it.
6. Every disagreement is read by the research session against the quoted provisions and put in one of three classes: the item is unclear; a coder misread or missed a provision; the text itself is ambiguous. Only the first class is a fault of the sheet. Rewrites follow from that reading and are marked as untested.

## What would prove the result wrong

- Two people coding the same ten texts with the same codebook reach clearly different figures.
- The same model coding the same text again gives different codes (not tested here).
- The copied texts differ from Constitute's on the passages compared.
