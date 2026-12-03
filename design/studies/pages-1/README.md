# Four pages: the paper, the eleven currents, the world, a marked constitution

Made on 3 December 2026 for the main session's asks of that day (backlog, #161, #163, #164, #165). One page with four views, filled from a real `match-6` record (seed 1, scripted governments) and from `client/constitution-profiles.json`. A study of the look, not a module: the main session can lift the styles and the markup into `client/`.

In Claude, private to the owner: https://claude.ai/artifact/6vuTgfSQSjSt322hKRnQMt

To open it here: `python3 -m http.server --directory design/studies/pages-1`.

## The paper (`#paper`)

- On pale stone, the quiet volume of the design system: a paper is read, not watched.
- The masthead is the name in the lettering of the emblem, with the rule in nine parts under it. The edition's number left, its years right.
- One lead story with a large headline; the other articles in columns (three on a wide screen, one on a phone); "The term in figures" as a table at the foot.
- **What a government says of its own decision is set apart** as a quotation with the line "The government's own words" and the year. The record's `measure` and statements are never set as plain report (the main session's rule for `measure`).
- Body text is IBM Plex Serif, the serif of the family the system already uses. This is a new face in the system and is a proposal.
- Earlier and later editions by two buttons and a list.

On whether the films should be cut from its lead stories: yes for the lead only, and only where the lead is an event that has a picture in the table of `../world-2/`. A film beside every article would make the paper a screen.

### Changed the same day: plain words (decision 167)

The owner found too many numbers and percentages: a reader wants the story in simple words. The page now rewrites each of the paper's sentences by rule before it sets them:

- "In 2026 the government set clean energy build-out 2 points of GDP above the level of 2025 (it had been 0)" becomes "In 2026 it put more money into clean energy".
- The paragraph of five figures on a term becomes "Over these four years people grew clearly richer, the public debt grew and people were less happy with their lives".
- "Morocco defaults, with debt at 90% of a year's income; 32% of the debt is written off and nothing can be borrowed for 4 years" becomes "Morocco has stopped paying its debts. About a third of what it owes is written off, and nobody will lend to it for four years."
- Governments that changed nothing and said nothing share one article, one sentence each.
- The table of figures is folded away under "The figures of this term".

The cut-offs between "a little", "clearly" and "much" are the design session's guesses (income over a term: 1%, 6%, 15%; debt: 5 points; life satisfaction: 0.15; democracy: 0.05). A sentence the rules do not know is printed as the record has it. The right place for this is the paper's writer in the engine; it is asked in the backlog.

### Changed on 3 December, afternoon: the paper the engine now writes (decisions 170, 175)

The engine writes the plain words itself now (`match-7`), so the page's own rewriting rules are gone. The page reads the new shape:

- A paragraph that is a government's own words is set as a quotation, signed with the government, the year and what it was about. The first thing a government said to the public in an edition stands large under the lead.
- "Life in ..." stands in a box under that government's report, with the paper's own line "Told from the country's figures. Nobody was asked."
- The other front-page stories follow the lead; then the governments, the answers from abroad, the notebook, the world.
- **A film stands beside the lead story only** (175), chosen by the approved table from the events the lead is about, with the line that it is a picture and not something the engine computed.
- The body is IBM Plex Serif (175).
- The record shown is the demonstration match of `engine/scripts/demo_relations.py 3`.

The eleven currents: the order shown is written on the grid as `data-order`, for the game to put in the record (175).

## The eleven currents (`#currents`)

- Eleven plates of the same size, colour and weight, with the name, the one line and where the current is found. No current has a colour or a picture of its own, so none looks better than another.
- **The order is drawn afresh at each visit**, so no current always stands first. This is a design choice for the research session to judge: the first card of a list is picked more often.
- The pick turns the plate dark with the gold ball (one gold thing per view) and shows the current's aim with two ways on: use it, or change it part by part.
- "Write it yourself" is a twelfth plate with a dashed edge, last.

## The world (`#world`)

- On slate. A year, a country.
- "Where the country stands": for income, life expectancy and life satisfaction, one line with every country as a tick, the other governed countries taller and lighter, the chosen one as the gold ball; in words, the figure and its rank.
- "The largest economies": eight rows, and the chosen country's own row if it is not among them.
- "Elsewhere": the record's news of the year, each with its mark, and "Dealt by the world" where the record says so.

**Should the globe read `countries`? Yes**, and it now does: `../world-2/` reads `match-6`; any country can be tapped and shows its course; news from elsewhere is marked on the globe.

## A marked constitution (`#marked`)

Decision 164, `docs/research/harmful-texts.md`: a public page does not print a marked text. The same match card is shown twice: as any match, and marked. In the marked card the constitution's place holds the sentence the research session fixed ("This constitution is in the research data, marked as hateful or violent.") and a link to the research data. The seam is ember, the colour for crisis, not crimson: nothing happened in the world. The decisions, the result and the paper stay.

## Checked, and not

- Opened in a headless Chrome at 390 by 844 and 1280 by 900: all four views draw, the pick and the year slider work, no script errors.
- Not checked: a real phone; the fonts (the test machine could not fetch them); a screen reader; a record with real AI statements, a `measure`, or answers from abroad, which the demonstration match does not have.

## What is weak, plainly

- The paper has no pictures yet and one layout for every edition.
- The world view is lists and lines; it is not joined to the globe page.
- The currents' texts are the main session's; nothing here judges them.
- The numbers on the marked card ("12 decisions") are placeholders.

## Files

`index.html` (everything), `data.js` (the cut-down record and the currents), `src/prepare.py`. Fonts from Google Fonts: Saira Condensed, IBM Plex Sans, IBM Plex Serif, all SIL Open Font Licence. Nothing else from outside.
