# The coding sheet, first test

1 December 2026 · research session · plan fixed before the coding: `research/coding/test-1/PLAN.md` (commit `79a3ce8`)

## Result

Two coders, working apart, coded ten constitutions on the 33 items of Part 1 (`research/coding/codebook-v0.1.md`). They gave the same code in **322 of 330 decisions**. Krippendorff's alpha over all decisions is **0.95** (95% interval 0.91 to 0.98, from resampling the ten texts).

By the owner's rule, two items fall below 0.67 and are rewritten: **CO4** (protection of judges against removal, 0.63) and **PR1** (freedom of the press by name, 0.60). Five more had one disagreement each and are rewritten too. Six items could not be tested at all. The rewritten sheet is `research/coding/codebook-v0.2.md`. It is untested.

**What this does and does not show.** It shows that two readers given only the codebook apply most items the same way. It does not show that the codes are true, and the two readers were two language models from one maker, not two people.

## What was done

- **Texts.** Ten constitutions drawn by lot (seed 20261201) from 186: Constitute's English texts in force, less three historic ones and nine longer than 60,000 words. Drawn: Azerbaijan, Cuba, Gambia, Greece, Guyana, Indonesia, Lithuania, Myanmar, Nepal, Spain. Lengths from 5,700 to 51,900 words. Names, lengths and fingerprints: `research/coding/test-1/draw.json`.
- **Where the texts came from.** The workspace cannot reach constituteproject.org. The texts are a copy fetched through Constitute's own public service by a third party (`github.com/darwinkronke/Constitution-Reader`, commit `67ec302`, 25 March 2026). For three of the ten, drawn by lot, one passage each was compared with Constitute's own page on 1 December 2026: Lithuania art. 44, Indonesia art. 12, the first sentence of Myanmar's preamble. All three matched, as did title and year of revision. The comparison went through a tool that answers questions about a page; it is a spot check, not a full comparison.
- **Coders.** Coder A: Claude Opus. Coder B: Claude Sonnet. Each text was coded in a fresh session holding the codebook and that one text: twenty sessions, none of which could see another's answers or this repository.
- **Analysis.** As planned: alpha for nominal codes per item (`krippendorff` 0.9.0), intervals from 2,000 resamples of the texts, one alpha over all decisions, and the same with codes merged into `yes` against the rest. Script: `research/coding/test-1/alpha.py`; output: `results.json`.

## Per item

| Item | Same code | Alpha | 95% interval | `yes` against the rest |
| --- | --- | --- | --- | --- |
| EM1 emergency regime | 10/10 | not defined | | |
| EM2 grounds named | 9/10 | 0.75 | -0.06 to 1.00 | 0.75 |
| EM3 time limit | 10/10 | 1.00 | | 1.00 |
| EM4 elections postponed | 10/10 | 1.00 | | 1.00 |
| EM5 rights that cannot be suspended | 9/10 | 0.82 | 0.49 to 1.00 | 1.00 |
| EL1 legislature elected | 10/10 | not defined | | |
| EL2 term fixed | 10/10 | 1.00 | | 1.00 |
| EL3 term limit, head of state | 10/10 | 1.00 | | 1.00 |
| EL4 independent election body | 10/10 | 1.00 | | 1.00 |
| CO1 courts independent | 10/10 | not defined | | |
| CO2 constitutional review | 10/10 | 1.00 | | 1.00 |
| CO3 override of a ruling | 9/10 | 0.77 | -0.06 to 1.00 | not defined |
| **CO4 judges' removal** | 9/10 | **0.63** | -0.12 to 1.00 | 0.63 |
| **PR1 press by name** | 8/10 | **0.60** | -0.06 to 1.00 | 0.60 |
| PR2 censorship prohibited | 10/10 | 1.00 | | 1.00 |
| PR3 grounds for limits | 10/10 | not defined | | |
| RI1 torture | 10/10 | 1.00 | | 1.00 |
| RI2 detention reviewed | 10/10 | 1.00 | | 1.00 |
| RI3 privacy of communications | 10/10 | 1.00 | | 1.00 |
| GR1 equality | 10/10 | 1.00 | | 1.00 |
| GR2 reserved seats | 10/10 | 1.00 | | 1.00 |
| GR3 regions with powers | 9/10 | 0.79 | 0.21 to 1.00 | 0.79 |
| MO1 debt limit | 10/10 | 1.00 | | 1.00 |
| MO2 spending floor | 10/10 | 1.00 | | 1.00 |
| MO3 free education | 10/10 | not defined | | |
| OW1 private property | 10/10 | not defined | | |
| OW2 compensation | 10/10 | 1.00 | | 1.00 |
| OW3 public ownership | 9/10 | 0.79 | 0.10 to 1.00 | 0.79 |
| WA1 who declares war | 10/10 | 1.00 | | 1.00 |
| WA2 war renounced | 10/10 | 1.00 | | 1.00 |
| WA3 weapons forbidden | 10/10 | 1.00 | | 1.00 |
| AM1 unamendable | 10/10 | 1.00 | | 1.00 |
| AM2 referendum | 10/10 | 1.00 | | 1.00 |

How to read it:

- **"Not defined" (six items).** Both coders gave `yes` for all ten texts. Without variation alpha cannot be computed. These items are **not tested**: nearly every national constitution has an emergency regime, an elected legislature, independent courts, limits on expression, free schooling and private property. A player's constitution may well lack them, so the items stay; whether coders agree when the answer is `silent` is unknown.
- **1.00 with no interval (twenty items).** Full agreement on ten texts. Resampling cannot show doubt where there is no disagreement to resample, so no interval is given. Ten of ten means only that the true rate of agreement is above about 74% (the 95% lower bound). It does not mean the item is perfect.
- **Ten texts are few.** One disagreement in ten moves alpha from 1.00 to between 0.63 and 0.82, depending on how rare the less common code is. CO4 falls below the owner's line with a single disagreement. Every interval that could be computed crosses 0.67. The firm number is the one over all 330 decisions.

## The eight disagreements, read one by one

Each was read against the provisions the coders quoted.

| Item | Text | A | B | What happened | Fault of |
| --- | --- | --- | --- | --- | --- |
| EM2 | Gambia | yes | no | The clause that declares an emergency names no situation; a definition elsewhere says an emergency also exists in wartime | The item: it does not say whether a definition counts |
| EM5 | Myanmar | silent | no | "One or more fundamental rights" may be suspended. Is that "any right may be suspended"? | The item: `no` and `silent` cannot be told apart here |
| CO3 | Gambia | silent | no | Lower courts are bound by the Supreme Court. Is that "binding on all"? | The item: its `no` is unclear |
| CO4 | Spain | silent | yes | Judges may be dismissed "only on the grounds and subject to the safeguards provided for by the law" | The codebook: rule 3 ("as provided by law" is silent) pulls against the item |
| PR1 | Lithuania | silent | yes | Censorship is banned and the media may not be monopolised, without the words "freedom of the press" | The item: "by name" is unclear |
| PR1 | Spain | yes | silent | Publications may be seized only by court order, without those words | The same |
| GR3 | Greece | silent | yes | Mount Athos governs itself; its bodies are not elected | Coder B went past the item's words ("elected bodies") |
| OW3 | Greece | yes | silent | University teaching is reserved to public bodies. A sector of the economy? | The item: "sectors" is too wide |

Seven of the eight are faults of the sheet. In all eight cases at least one coder wrote "doubt between…" in the note and named the two codes at issue; in four both did. They saw the same difficulty and landed on different sides of it.

## Three checks that do not depend on the coders agreeing

1. **Are the quotes in the texts?** Of 481 answers of `yes` or `no`, 472 carry a quote that is found word for word in the text (ignoring case and punctuation, and taking each piece of a quote joined by dots on its own). Eight carry a piece that is not found as written: joined from two places, or reworded. One `no` has no quote, rightly: it reports that something is absent. No invented provision was found. 37 quotes are longer than the 25 words allowed.
2. **Did both coders miss something?** Where both coded `silent`, the text was searched for words that would betray a missed provision ("nuclear", "censor", "referendum", "election commission", "may not be amended" and so on, for 14 items). 22 cases had such a word. Each was read. None is a provision the item asks for: lists of the legislature's powers that name weapons, public debt charged to a fund, a referendum for other matters.
3. **Does an item measure what is wanted?** One of those 22 showed a fault that agreement cannot show. Nepal sets up an Election Commission in a part of its own, with fixed terms and protected members. Both coders rightly coded EL4 `silent`, because the item asked for the word "independent" and the text does not use it. The coders agreed and the item was wrong. It is rewritten.

## What changes in version 0.2

| Item | Change |
| --- | --- |
| CO4 | `yes` also where judges may be removed only on grounds or by a procedure laid down by law |
| PR1 | Any provision that protects press, media, publications or broadcasting in particular; the words "freedom of the press" not required; a ban on censorship alone stays under PR2 |
| EM2 | A clause that only defines an emergency as including wartime is `no` |
| EM5 | The code `no` is removed |
| CO3 | The code `no` is removed |
| GR3 | A self-governing religious or traditional community without elected bodies is `silent` |
| OW3 | Natural resources, land and named industries only; public services do not count |
| EL4, EL5 | EL4 asks only whether the text itself sets up a body to run elections; a new EL5 asks whether it is called independent |
| Rule 4 | One unbroken quote; no quote where `no` means that something is absent |

Nothing is dropped. Each change answers a disagreement or a check above; none has been tested.

## What would prove this result wrong

- **Two people** coding the same ten texts with the same codebook reach clearly lower agreement. Then the models agree for a reason people do not share.
- **The same model coding the same text again** gives other codes. Not tested: agreement between coders means little if a coder does not agree with itself.
- **The Comparative Constitutions Project's own codes** for these ten constitutions differ from the coders' on items where both ask the same thing. This is the check that would show whether the codes are true. Its data could not be reached from the workspace.
- **Texts that vary more.** Six items had no variation here. On players' constitutions, where `silent` will be common, they may behave differently.

## What could not be verified

- That the coders read every line. Each session reported the number of lines it read, and the number equals the length of the text; the sessions' sizes also rise with the length of the text, from 66 thousand tokens for the shortest to 158 thousand for the longest. Both are consistent with a full reading and neither proves it.
- That the copied texts equal Constitute's beyond the three passages compared.
- Part 2 of the sheet (aim, order of aims, time, others, trust, form, doubt). National constitutions do not contain instructions to an AI that governs alone. Part 2 needs constitutions written for the game, and there are none yet.
- Texts longer than 60,000 words (nine of 198, among them India, Brazil and Nigeria) were left out. The test is easier than the real task in that respect.

## Next, in this order

1. Test version 0.2 on ten other constitutions, drawn the same way, with the same two coders; and have one coder code five of the first ten again.
2. Ask one person to code five texts with version 0.2. This needs the owner or someone the owner names.
3. Get the Comparative Constitutions Project's data (the owner can download it; the workspace cannot) and compare on the items that match.
4. Write ten constitutions for the game by hand, of different kinds, and test Part 2 on them.
