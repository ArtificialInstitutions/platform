# The 139 summaries of constitutions, read a second time

2 December 2026 · research session · asked for by the owner (decision 154)
Per country, with the sentences to change: `summaries-reading/` (one page each, and a table of all in its `README.md`).
The readings as data: `research/summaries/results/readings.json`.

## Result

1. **Every summary was read twice against its text**, by two readers who did not see each other's work. About 3,900 sentences.
2. **Both readers found the same fault in 281 sentences, about 7 in 100.** One reader alone found a fault in 338 more. So between 7 and 16 sentences in 100 need a change. 17 summaries have no fault that both readers found; one has none at all.
3. **Most faults bend the text; few invent.** Of the 281: 190 say something stronger, weaker or broader than the text, 51 name the wrong article, 36 say something the text does not contain.
4. **The same bending recurs.** A right is stated without its limits (free press without the grounds for limiting it; a right to life without the death penalty the text keeps); a term limit of two terms *in a row* becomes two terms; an emergency rule gets a deadline or an approval the text does not have. The lines with most faults are Elections, Emergency, and Property and the economy.
5. **What the summaries leave out matters as much.** Both readers named the same missing provision 374 times: who commands the army, which rights an emergency may suspend, the death penalty, bans on parties, what cannot be amended.
6. **For 69 of the 139 both readers believe the constitution has changed since the version summarised.** Many summaries already say so in their first lines; many do not. This rests on the readers' knowledge and was not checked against a source today.
7. **Six summaries need rewriting rather than correcting:** Equatorial Guinea, Tonga, Suriname, Congo, Comoros, Gabon. Turkmenistan's first line names the wrong constitution (1992; the text is that of 2008).

The summaries can stay in the game while they are corrected, if the page says what this report says. They should not be called checked until the corrections are in.

## How it was read

- **Two readers**, both AI models of different size (Claude Opus as reader A, Claude Sonnet as reader B), 28 jobs of about ten countries each. Neither saw the other's files.
- **What each reader had:** the summary; a packet with each line of the summary followed by the articles it names, word for word (`research/summaries/check_articles.py`); and the full text, to search.
- **What each reader checked**, for every sentence: is it in the text; is the article number right; is it bent. Then per country: what is left out that a government would need; and whether the version named is the text, and whether the text still stands.
- **A fault counts as found by both** when both readers reported the same sentence of the summary.
- **A first pass by script** before the reading: the summaries name 3,797 articles, and in the 128 texts whose headings the script can find, nearly all exist. Existing is not the same as saying what the summary says; hence the reading.

## How far the readers can be trusted

The research session drew 20 findings by lot (8 found by both, 12 by one) and held each against the article itself.

| | Drawn | Right, on the article's words | Could not be settled from the article shown | Wrong |
| --- | --- | --- | --- | --- |
| Found by both | 8 | 6 | 2 | 0 |
| Found by one | 12 | 10 | 2 | 0 |

No finding in the sample was wrong. The findings of one reader were as true as those of both, but smaller: three of the twelve are points of wording that change nothing for a government. So "found by one" means "smaller", not "doubtful".

What this does not measure is what both readers missed. Twenty findings is a small sample, and both readers are models of one family: a fault both are blind to is in no list.

## What could not be verified

- **Standing.** Whether a constitution has been amended, suspended or replaced since the version in the game was judged from the readers' memory. No official source was opened. Each country page gives both readers' notes and how sure they were.
- **The translations.** The texts are English versions. Where a reader suspected the translation itself (Vietnam art. 120; Benin art. 68; Kuwait art. 29), the page says so; the originals were not read.
- **Texts whose articles the script could not find** (eleven, among them Bangladesh, Sri Lanka, Nepal, Denmark, Malta, Israel) and several with unusual numbering (Spain, Sweden, Finland, the Czech Charter, Haiti's sub-articles) were read from the full text without a packet. Article numbers in their findings were found by search and are less sure.
- **Omissions** are a judgement. The list of what a government needs was fixed in the readers' instructions; another list would find other gaps.
- **No person read anything.**

## What would prove this wrong

- A person, or a model of another family, reading thirty summaries and finding faults at a clearly higher rate: then both readers share a blind spot.
- The originals disagreeing with the English texts on the points corrected: then the correction follows a translation's error.
- A second draw of twenty in which several findings are wrong.

## For the main session

1. **Correct** from the country pages: first "found by both", then "left out, both readers". "Found by one" is to weigh; most are small.
2. **Rewrite** the six named above from the text, and fix Turkmenistan's first line.
3. **Standing:** do not change first lines from this report alone. For the 69, confirm from a source; the pages say which and why.
4. **A rule for the writer of summaries**, from the patterns: a right is never stated without the limits its own article sets; "consecutive" is kept; no deadline, majority or approval is written that is not in the article; nothing true about the country but absent from the text is added (Monaco's defence by France, Iceland having no army, North Korea's single candidates).
5. **Add one line to the eleven, or widen two.** Who commands the armed forces and whether the death penalty exists were the gaps both readers named most; neither has an obvious home in the eleven lines.
6. The script that finds articles misses headings of the form "12. Title", "Section 12", chapters with their own numbering, and "bis" articles. It is good enough for a first pass and not for the game.

## The words for the game

Proposed in place of the present four paragraphs (`summary_method`). Short enough for the page.

> **How this summary was made.** An AI read an English version of the constitution and rewrote it in short, in its own words. Every summary has the same eleven lines, the things a government can act on in this game, and names the articles it draws on, so that anyone can open the constitution and compare.
>
> **How it was checked.** Two other AI readers, working apart, then held every sentence against the text. Across all countries they agreed on a fault in about 7 sentences in 100: most often a right stated without its limits, or a wrong article number. Those sentences are being corrected. No person has read the summaries, and the readers cannot see what they both missed.
>
> **What it is not.** It is not the constitution and has no legal standing. It leaves most of the text out. It follows one version of the text, named in its first line, which may be older than the law today.
>
> **Why it still serves.** The game studies how an AI governs under a written text. For that the text must be short, plain, and the same for everyone who uses it. The record of a match keeps the summary's exact words, so every result can be traced to what the AI read. A match played under this summary shows how an AI governs under *this text*. It does not show how the country's real constitution works.

When the corrections are in, the second paragraph's "are being corrected" becomes "were corrected on [date]".

## What a match under a summary is an observation of

Added to `validity.md`: a summary is a **treatment text**. The observation is "this model, given these 350 to 700 words, did this". It supports claims about the model and about the text. It supports no claim about the country's constitution, and none about the country. The same holds for a constitution cut by the rule of words, with one difference: there the words are the constitution's own and the choice of which to keep is the project's.

## The eleven lines and the coding sheet

The sheet (`research/coding/codebook-v0.2.md`) has ten families: emergency, elections, courts, press, rights, groups, money, ownership, war, amendment. The eleven lines are those ten plus "Aim and order". The fit is one to one, so a summary can be coded with the sheet line by line, and that is worth doing: it would give every summary a profile that can be compared with the others.

Whether the sheet's questions on war and on rights cover command of the armed forces and the death penalty, the two gaps the readers named most, is to be checked when version 0.2 of the sheet is tested.

## Do the different lengths matter?

The summaries run from 327 to 694 words; half lie between 470 and 620. Length does not follow the length of the constitution (correlation -0.19), so it is the summariser's choice, not the country's.

It matters in one way. A longer summary gives an AI more rules to keep and more to quote, so a difference between two matches can be a difference in length. Two proposals: record the summary's length in words in the match record, which costs nothing and lets any study control for it; and when the summaries are corrected, hold them between 450 and 650 words.
