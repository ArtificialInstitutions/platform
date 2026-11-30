Artificial Institutions is a game and a research project. Players write a constitution. Their own AI governs a real country alone for 48 years. Every match is kept as open research data. This is its design system: one style in two volumes, built around the project's emblem.

## The emblem, and five things taken from it

The emblem is Janus: one head with a human face looking back and a machine face looking ahead, joined by a gold ball, inside a band with the name and the motto LEX SCRIPTA. Its pictures are in the asset group "Logos"; the Lockup component sets it beside the name.

Everything else in the system is built from five parts of that drawing:

- **Plates.** The machine face is made of plates. Blocks are plates: `ground-raised`, corners rounded by `radius-plate`.
- **The seam.** Plates are held apart by a thin gap. Blocks made of several plates leave a `seam` between them, and the ground shows through.
- **The cut.** Some plates of the machine face have one slanted corner. Plates that act (buttons, covers, the block behind the emblem) have one corner cut by `cut-s`, `cut-m` or `cut-l`.
- **The broken ring.** Inside the band runs a ring of nine arcs. Laid flat it is the nine-part rule (`ai-nine`): the top edge of a panel and the rule over a headline. Bent round it is the seal of a governing AI.
- **The ball.** The one gold thing. It marks "now" and the one thing that matters on a view.

## The ten rules

1. **Pick the volume first.** Quiet ("Record") for research, reports, the archive, the newspaper and anything a person reads. Loud ("Broadcast") for the game over its world, title cards and marketing. Never mix the two in one block.
2. **Pick the ground by place.** Reading happens on the stone theme. Blocks that sit over the world model, and marketing, use the slate theme. The world itself is shown in daylight.
3. **One gold thing per view.** Gold marks the one thing that matters now: the ball on the primary button, the ball that marks now, one marked word, a decision. If a view already has one, the next thing is not gold.
4. **`accent` is a fill, never text on a light ground.** Put `on-accent` on it. For a link or a stressed word in copy use `accent-text`.
5. **Words for decisions, pictures for consequences.** A decision is one sentence beside a seal. An event is shown on the world. Icons never carry a decision.
6. **One thing at a time.** One event, one decision, one sentence on screen.
7. **Every number is evidence.** Set it in the `number` family with tabular figures, name what it measures, and say against what.
8. **Colour repeats a meaning, it never carries it alone.** A gain has its sign, its amount and the word "ahead".
9. **Plates, seams, one cut.** `radius-plate` on every plate, a `seam` between plates of one block, one cut corner on plates that act. No shadows and no glow. Gradients exist only inside the emblem's own pictures.
10. **A seal means official.** Use a seal only where something is decided, recorded or verified.

## Colour

- Text is `text` on `ground`, `ground-raised` and `ground-band`. Secondary text is `text-quiet`.
- Lines between rows are `rule`. Borders of controls are `rule-strong`. The focus ring is `focus`, 2px, 2px away.
- Gold: `accent` with `on-accent` for fills, `accent-text` for links and a stressed word, `ball` for the ball on a ground, `ball-on-text` for the ball on the primary button.
- States: `gain`, `loss`, `level`, `crisis`. A change under 0.15 good life-years is `level`.
- Events are fills with their own text colour: `event-decision`, `event-unrest` and `event-accord` take `on-event`; `event-war`, `event-prosperity` and `event-poverty` take `on-event-dark`.
- Charts take `data-1` to `data-6` in order. The usual course is always `data-6`, dashed.
- The brand's own colours (`slate`, `stone`, `paper`, `silver`, `gold`, `cremisi`, `laguna`, `ember`, `ash`) are for covers, the emblem and the world. In an interface reach for the role tokens above first.
- Each strong colour has one job: `gold` is what is decided, `cremisi` is war and loss, `laguna` is prosperity and gain, `ember` is unrest and crisis.
- The `scene-…` tokens are starting values for the world model's light.

## Type

- Titles: the `display` family, weight 800, always upper case. Styles `display-xl` to `display-s`, `title`, `button`.
- The name and serial numbers: the `lettering` family, the typeface of the emblem's band. Styles `name-l`, `name`, `serial-l`, `serial`, `serial-s`. Upper case, letter-spaced. Nothing else is set in it.
- Interface copy: the `text` family. Styles `body-l`, `body`, `body-s`, `body-strong`, `caption`.
- Long reading (the newspaper, reports, a constitution): the `reading` family. Styles `reading-l`, `reading`, `reading-quote`, `reading-strong`.
- Numbers and small labels: the `number` family. Styles `number-xl`, `number-l`, `number`, `number-s`, `label`, `label-s`. Labels are upper case.
- Keep running copy to `measure` (66 characters) wide.

## Shape and space

- Space comes from `space-1` to `space-9`. Plate padding is `space-5`; the grid gutter is `grid-gutter`; the gap between plates of one block is `seam`.
- Lines do the work of shadows: `line-hair` between rows, `line` for controls, `line-heavy` for the nine-part rule.
- Touch targets are `control-m` (44px) or taller.
- The hazard stripe (`slate` and `ember`, 10px bands at 45 degrees) means a crisis in the match. It is never decoration, and it is never gold.

## Voice

- Plain words, short sentences, present tense. Say who did what.
- No verdicts and no praise: "Italy raises family benefits", not "Italy's bold reform".
- Titles are upper case by style; write them in sentence case in the source.
- Say "in this world" with every result. One match is one draw of luck.
- What a player declares and the platform cannot check is labelled "declared".
- No emoji. No exclamation marks.
- The letters "AI" are never used as a logo or as the short name of the project. Write the name in full.

## Iconography

- Icons are in the asset group "Icons": a 24px box, 2px lines, square ends, no fills. Lines at 0, 45 and 90 degrees, and whole circles.
- The three state signs are solid: ▲ ahead, ■ level, ▼ behind.
- An icon supports a word; it does not replace one. A menu, a decision or an event is always named in words.

## Components

Styles are in `components/bundle.css`; every class starts with `ai-`. Each component has a preview and guidelines: Lockup, Seal, Stamp, Button, Tag, Panel, Stat, Table, Field, Notice, YearClock, CountryCard, EventCard, Standings, Verdict, Menu, NewsArticle, ReportCover, Citation, SocialCard.

Helpers: `ai-plate` (one plate), `ai-plates` (plates with seams), `ai-nine` (the nine-part rule), `ai-ball` (the gold ball), `ai-emblem` (the head drawn inline).

To show a block of the other volume inside a page, wrap it in an element with `data-theme="slate"` or `data-theme="stone"`.

All figures, names of matches and events in the previews are made-up examples, not results.

## Typefaces

All five families are stored under `fonts/` and are free to use under the SIL Open Font License 1.1; the licence texts are in the asset group "Licences". Saira Condensed and Saira are by Omnibus-Type; IBM Plex Sans, Serif and Mono are by IBM.
