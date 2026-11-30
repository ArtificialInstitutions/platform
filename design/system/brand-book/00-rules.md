# The rules

Artificial Institutions is a game and a research project. Players write a constitution. Their own AI governs a real country alone for 48 years. Every match is kept as open research data. This is its design system: one style in two volumes.

## The ten rules

1. **Pick the volume first.** Quiet ("Record") for research, reports, the archive, the newspaper and anything a person reads. Loud ("Broadcast") for the game over its world, title cards and marketing. Never mix the two in one block.
2. **Pick the ground by place.** Reading happens on the sand theme (`ground` is paper). Blocks that sit over the world model, and marketing, use the ink theme. The world itself is shown in daylight.
3. **One loud thing per view.** `accent` marks the one thing that matters now: the primary button, one word, the current part of a match, a decision.
4. **`accent` is a fill, never text on a light ground.** Put `on-accent` on it. For a link or a stressed word in copy use `accent-text`.
5. **Words for decisions, pictures for consequences.** A decision is one sentence under a seal. An event is shown on the world. Icons never carry a decision.
6. **One thing at a time.** One event, one decision, one sentence on screen.
7. **Every number is evidence.** Set it in the `number` family with tabular figures, name what it measures, and say against what.
8. **Colour repeats a meaning, it never carries it alone.** A gain has its sign, its amount and the word "ahead".
9. **Square, cut, flat.** `radius-0` everywhere. One corner cut by `cut-s`, `cut-m` or `cut-l` on blocks that act. No shadows, no gradients, no glow.
10. **A seal means official.** Use a seal only where something is decided, recorded or verified.

## Colour

- Text is `text` on `ground`, `ground-raised` and `ground-band`. Secondary text is `text-quiet`.
- Lines between rows are `rule`. Borders of controls are `rule-strong`. The focus ring is `focus`, 2px, 2px away.
- States: `gain`, `loss`, `level`, `crisis`. A change under 0.15 good life-years is `level`.
- Events are fills with their own text colour: `event-decision`, `event-war`, `event-unrest`, `event-prosperity`, `event-accord` take `on-event`; `event-poverty` takes `on-event-dark`.
- Charts take `data-1` to `data-6` in order. The usual course is always `data-6`, dashed.
- The brand's own colours (`ink`, `sand`, `paper`, `acid`, `spice`, `phosphor`, `signal`, `ash`) are for covers, the mark and the world. In an interface reach for the role tokens above first.
- The `scene-…` tokens are starting values for the world model's light.

## Type

- Titles: the `display` family, weight 800, always upper case. Styles `display-xl` to `display-s`, `title`, `button`.
- Interface copy: the `text` family. Styles `body-l`, `body`, `body-s`, `body-strong`, `caption`.
- Long reading (the newspaper, reports, a constitution): the `reading` family. Styles `reading-l`, `reading`, `reading-quote`, `reading-strong`.
- Numbers and small labels: the `number` family. Styles `number-xl`, `number-l`, `number`, `number-s`, `label`, `label-s`. Labels are upper case.
- Serial numbers only: the `stencil` family. Styles `serial-l`, `serial`, `serial-s`. Never set words in it.
- Keep running copy to `measure` (66 characters) wide.

## Shape and space

- Space comes from `space-1` to `space-9`. Card padding is `space-5`; the grid gutter is `grid-gutter`.
- Lines do the work of shadows: `line-hair` between rows, `line` for controls, `line-heavy` for the top edge of a panel and the rule over a headline.
- Touch targets are `control-m` (44px) or taller.
- The hazard stripe (`ink` and `acid`, 10px bands at 45 degrees) means a crisis in the match. It is never decoration.

## Voice

- Plain words, short sentences, present tense. Say who did what.
- No verdicts and no praise: "Italy raises family benefits", not "Italy's bold reform".
- Titles are upper case by style; write them in sentence case in the source.
- Say "in this world" with every result. One match is one draw of luck.
- What a player declares and the platform cannot check is labelled "declared".
- No emoji. No exclamation marks.

## Iconography

- Icons are in the asset group "Icons": a 24px box, 2px lines, square ends, no fills. Angles of 0, 45, 60 and 90 degrees only.
- The three state signs are solid: ▲ ahead, ■ level, ▼ behind.
- An icon supports a word; it does not replace one. A menu, a decision or an event is always named in words.

## Components

Styles are in `components/bundle.css`; every class starts with `ai-`. Each component has a preview and guidelines: Lockup, Seal, Stamp, Button, Tag, Panel, Stat, Table, Field, Notice, YearClock, CountryCard, EventCard, Standings, Verdict, Menu, NewsArticle, ReportCover, Citation, SocialCard.

To show a block of the other volume inside a page, wrap it in an element with `data-theme="ink"` or `data-theme="sand"`.

All figures, names of matches and events in the previews are made-up examples, not results.

## The mark

The mark is not final. The Lockup uses a working mark; five candidates are in the card MarkCandidates and in the asset group "Mark candidates". Until one is chosen, use the working mark from the asset group "Logos" and do not draw a new one.

## Typefaces

All five families are stored under `fonts/` and are free to use under the SIL Open Font License 1.1; the licence texts are in the asset group "Licences". Saira Condensed and Saira Stencil One are by Omnibus-Type; IBM Plex Sans, Serif and Mono are by IBM.
