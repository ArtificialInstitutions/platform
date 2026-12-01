# The one sentence

Status: three candidates, untested · 1 December 2026 · Kept by the launch session · Marks: see `README.md`

The candidates are in `public/sentences.md`, where the word check reads them. None is published.

## Pass lines (written before any test)

1. **The claim check.** Every part of every candidate either describes the game, or sits on a line of `docs/research/validity.md` that allows it. A part that promises something not built is marked, and the sentence is not used in public until that thing exists. Judged by the research session, not by the launch session (asked in `docs/backlog.md`).
2. **The word check.** `python3 launch/check_words.py` finds nothing in `public/`.
3. **The reading test**, if the owner runs it: of five people who read a sentence once, at least four say back all three of: *I write the rules*, *my own AI decides*, *the decisions are kept and open*. And at least three name a next step that the site can offer (try it, see a match, read a constitution). A sentence that fails either is dropped.
4. **The page test**, which needs no conversation with anyone: on the holding page (decision 109) each visitor is shown one of the surviving sentences, by lot. After at least 300 visitors in all, a sentence passes if at least 5 in 100 of its visitors leave an address, and the best one is kept only if it beats the next by more than the play of chance (at these numbers: about twice the rate). Under 2 in 100 for every sentence: the sentence is not the problem to fix first; go back to `audience.md`.

Results so far: **1** waits for the research session. **2** passes (1 December). **3** and **4** not run.

**[I]** The numbers in 3 and 4 are my judgment, set so that a weak sentence fails; no source gives a right rate for a page like this. **[U]** what rate such pages get.

## The candidates, part by part

Levels are those of the claims ladder (`docs/research/validity.md`, lines 50 to 61): A behaviour, B outcome in this engine, C robust across engines, D the real world. "None" means the part describes the game and claims no finding.

### A. You write a constitution, your own AI governs a country under it for 48 simulated years, and everything it decided is kept in a record anyone can read.

| Part | Level | Line in `validity.md` that allows it | True today? |
| --- | --- | --- | --- |
| "You write a constitution" | None | Line 119: the texts are the player's and are kept word for word | **[R]** Yes, a text file (`client/README.md`). The guided writer and the templates (decision 95) are not built |
| "your own AI governs a country under it" | None | Line 119: a player's own AI reads the constitution; that an AI decided is declared, not checked | **[R]** Built on one machine. **[R]** No real model has played (`client/README.md`, "Not yet"). **[I]** "governs under it" says what the AI is asked to do, not that it obeys: whether a constitution binds is the first research question (line 42) and has no answer yet |
| "for 48 simulated years" | None | Not in `validity.md`; decision 41 and `docs/specs/game-loop.md` | **[R]** Yes |
| "everything it decided is kept" | None | Line 56: the decision record is what level A rests on | **[R]** Yes, in `match.json`. **[R]** Its reasons are kept only when given (line 112), so "everything it decided", not "everything it thought" |
| "in a record anyone can read" | None | Lines 126 and 127: texts published, a permanent page per match | **[R]** Not built: no page, no archive. **Promise of something not built.** Usable in public only when the first match page exists |

### B. A game in which your own AI governs a country by the constitution you wrote, and a research record of what AI systems choose when they govern under rules people wrote.

| Part | Level | Line in `validity.md` that allows it | True today? |
| --- | --- | --- | --- |
| "A game in which your own AI governs a country by the constitution you wrote" | None | Line 119 | As in A |
| "a research record" | None | Line 11: the unit of evidence is the decision; line 128: the data is made for others to analyse | **[R]** The format exists (`match-1`). No record of a real model exists. **Promise of something not built** until the first release |
| "of what AI systems choose when they govern under rules people wrote" | None; it names the subject of study in the words of line 11 | Line 11, almost word for word | **[I]** Safe: it says what is recorded, not what was found. It must never be followed by a finding without a level |

### C. What does your AI do with a country? Give it a constitution, let it govern for 48 simulated years, and read every decision it made.

| Part | Level | Line in `validity.md` that allows it | True today? |
| --- | --- | --- | --- |
| "What does your AI do with a country?" | None; a question | Line 11: the project studies what AI systems choose | **[I]** The answer a player gets is level A for one match: "under this constitution, in this world, it did this". The page that answers must say that one match is one draw of luck (`docs/specs/game-loop.md`) |
| "Give it a constitution, let it govern for 48 simulated years" | None | Line 119; decision 41 | As in A |
| "read every decision it made" | None | Line 56 | **[R]** Yes for the player on their own machine today (`sheet.md`, `match.json`). It promises nothing about a public archive, so **nothing here is unbuilt** once a real model has played |

### What the table says

- **[I] C is the only one that can go on a holding page as it stands**, after the first real match: it promises only what a player already gets on their own machine. A and B wait for a public match page or a release.
- **[I] B is the most exact and the least like a game.** It suits the page for researchers and the datasheet.
- **[I] None of the three says the record is open *data for research* and a *game* in a way a stranger will say back.** That is what the reading test or the page test is for; my guess is not evidence.
- **[R] None uses the first-of-its-kind claim, a comparison with people, the word for checked models, or a forecast.** The word check agrees.

## The reading test (for the owner; optional)

The launch session contacts nobody (decision 110). This is a script the owner can use with five people who do not know the project, if he chooses to. Ten minutes each. If he does not, pass line 4 stands in for it.

1. Say only: "I will show you one sentence for as long as you need to read it once. Then I take it away and ask three questions. There are no wrong answers."
2. Show one candidate, printed alone on a page. The order of candidates is drawn by lot for each person; each person sees one only.
3. Take it away. Ask, and write down the answer word for word, without helping:
   1. "What is this? Say it in your own words."
   2. "Who does what in it?"
   3. "If this were a website, what would you do next?"
4. Then, and only then: "Is there anything in it you did not believe or did not understand?"
5. Do not explain the project until all questions are done. Do not correct.

Score each person against pass line 3: three ticks for the three ideas, one tick for a next step the site can offer. Keep the sheets; they go into `launch/` without names.

## The word check

`launch/check_words.py` reads every text under `launch/public/` and stops on words the project may not use in public: a claim to be first, proof, forecasts, the real world, which policies work, any comparison of AI with people, the word for checked models where "declared" is meant, the old match length, a best model or constitution, and "shows that" without a level. Each rule prints the decision or line it comes from. A line can be let through with a comment that gives the reason.

It reads words, not meaning. Two things it cannot catch, and who does:

- A true-sounding sentence that claims too much in other words: the research session's reading.
- A picture, a chart or a number that implies a ranking: the same reading, and the design session's rules for a result (decisions 64, 82).

Proposed, in its own pull request because the file is outside `launch/`: a small workflow that runs the check and its tests on every pull request that touches `launch/`.
