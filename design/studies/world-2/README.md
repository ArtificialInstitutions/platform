# The world, second study: a match played on a globe that turns

Made on 2 December 2026, after the owner said: "Please move on with the project. Let's try to reach completeness." It is a study, not a module of the game: one page, no build step, no spec yet. It answers two asks in the backlog: the main session's (connect the match screens to a record) and the research session's (say on every mark whether an event was dealt or caused; what the government did before who won; no seal on numbers the engine's name does not cover).

In Claude, private to the owner: https://claude.ai/artifact/VJcqpkXbDXG7qEcLckzCGx

To open it here: `python3 -m http.server --directory design/studies/world-2` and go to `http://localhost:8000`. It does not work opened as a file, because a browser will not hand a picture from disk to the graphics card.

## Changed on 3 December: today's record, and every country

- The page now reads a `match-6` record (engine 0.4.0, seed 1). `src/prepare.py` is rewritten for it and needs `pycountry`.
- **Any country can be tapped**, not only the eight of the match. A country nobody governs shows its income, life satisfaction and life expectancy from the record's `countries`, and its news from `elsewhere`.
- Wars and defaults elsewhere are small marks on the globe.
- An event the record marks as dealt says "Dealt by the world". A political opening or a broken political order is a plain mark with no picture.
- A policy that carries a `measure` shows it under the line as "The government says", never as what happened. A debt below zero is shown as savings.
- Twenty small states have no outline on this map and cannot be tapped.

## Changed on 3 December: from the globe into the film (decision 167)

Before, a mark opened a small plate over the globe: a cut. Now it is one move. The globe turns to the country and goes down toward it; as it gets close the land blurs and grows, and the film comes up out of it and fills the whole stage, with the record's sentence on a plate at the foot. "Back" runs it the other way and returns to where the viewer was. With reduced motion set, the film simply takes the globe's place. An event with no picture keeps the globe and shows only the plate.

It is a blend of two pictures, not one world: the film is not drawn on the land the globe shows.

## Changed on 3 December, afternoon: the whole world, and the acts between countries on the globe's own land

Decisions 175, 176 and 182. The page now reads a `match-7` record: the demonstration match of `engine/scripts/demo_relations.py 3`, five scripted governments, in which each of the fifteen ways two countries can touch happens at least once.

- **The whole world first (182).** The page opens on the whole globe, turned to the country in view. Nothing in it assumes a region.
- **An act between two countries is laid on the globe itself.** Tapping its mark turns the globe until the two countries lie side by side, the one that acted on the left; an arc joins them, dotted for a private act; and the figures of the act (a car with a letter, a table and flags, lorries, tanks, a cloud) play on the land between them. Nothing is cut away and no film takes the globe's place. The figures are the films of `../relations-1/` rendered with nothing under them (`between.py <name> over`) and packed into one picture of 8 by 5 frames each (`src/sheets.py`, `ovr/`), so they play on any phone.
- **A private act (175)**, a letter or a pact offered, shows its mark and its figures only when the country in view is one of the two. For anyone else there is nothing on the globe; the paper says the two were in contact.
- **Answers by countries nobody governs** (sanctions, arming) are marks on those countries and open the same way.
- **The table of pictures is the approved one (175)**, with the four new prosperity films.
- A mark for an act between countries is two joined dots: crimson for war, a broken pact, an ally attacked and a nuclear strike; ember for sanctions and arming; silver for the rest.

What this is not yet: the events inside one country (poverty, prosperity, protest) still open as a film that takes the globe's place. And the figures are much larger than the land: board pieces on a map, not a scene at scale.

Borders that move (176): the outlines the page draws come from `data.js`, one list of rings per country, so a record that carries changed borders can be drawn as it is. Nothing moves yet; the spec is the main session's.

## What it does

- **The globe** is the Earth of `../world-1/` in dark space with no glow (decision 101). It turns by dragging, zooms by pinching, the wheel or the buttons. Around the Mediterranean it switches to the finer map of the first study.
- **It plays a record.** `data.js` is a `match-2` record cut down (`src/prepare.py`): seed 1, eight scripted governments, 2026 to 2073 governed and played out to 2097. A clock steps through the years.
- **A decision** is a broken ring of nine arcs on the country, gold on the country in view and silver on the others (one gold thing per view).
- **An event** is a mark on the country: a crimson cross for war, a crimson triangle down for a fall in income, a green triangle up for a rise, an ember diamond for a default, an ember ring for the sign of low life satisfaction. Each has a shape as well as a colour.
- **Tapping a mark** opens a plate with the picture and three lines: the record's own sentence, where the event came from, and that the picture is a sign.
- **The sheet** puts "What the government did" before "What happened", then three figures. At the end it says in one sentence how the country ended against its usual course, with the caveat that one match shows nothing about whether a government is good. There is no seal on the finished match.

## The rule for pictures (the same for every country)

| In the record | Picture |
| --- | --- |
| Income per person 10% below its peak | The lights of a city go out (`../events-1/`, left as it is, decision 134) |
| 20% below its peak | Cars queue at a petrol station |
| 30% below its peak | A factory goes cold (new) |
| Extreme poverty rises again | Shutters come down on a shop street (new) |
| A default | Shutters come down on a shop street |
| Income 1.5 times its 2025 level | A factory at full power (decision 175) |
| 2 times | Data centres go up and light up |
| 3 times | A rocket is launched |
| 4 times, or extreme poverty halved | A city at dusk: lamps come on avenue by avenue, signs light up, fireworks |
| One of the fifteen acts between two countries | Its figures laid on the globe between the two (below) |
| A war starts; fighting subsides | The war stills of `../world-1/` |
| Life satisfaction 0.5 or more below its highest since 2025 (first year, and again only after it has come back to within 0.25) | A march. Not in the record: worked out on the page, and the plate says so (decision 136) |

The two new poverty films are the prosperity stagings of `../events-2/` played backwards in flat grey light, which the blind naming there read as "getting poorer" (`../events-2/src/rise.py`, last argument `fall`).

## Where each event came from

The page says what the record lets it say, following `docs/research/validity.md`, "Signs on screen":

- a change of policy: "Followed from the government's decision";
- a world recession: "Dealt by the world";
- a war starting: "Drawn by chance. The record names no decision behind it";
- everything else: "The record names no cause", because `causes` is empty on every threshold and default. The ask to the main session in the backlog stands.

## Checked, and not

- Opened in a headless Chrome at phone size (390 by 844) and at 1280 by 800: the globe draws, dragging turns it, a tap on a country selects it, a mark opens its plate, the clock plays, no script errors.
- Not checked: a real phone or its graphics chip; the page inside Claude after publishing; the two fonts, which the test machine could not fetch; a screen reader. The globe itself has no keyboard control; the country buttons, the clock and the zoom buttons do.

## What is weak, plainly

- The governments are scripted rules, not AIs. No real match has been put through it.
- The pictures are the grey-box films, not the land under the mark, and the war still is of another country.
- The projection is flat-on: no slant toward the horizon when close, unlike the stills of `world-1`.
- Only the eight countries of the match can be picked. The rest of the world is a picture.
- It reads a finished record only. A running match (`live.json`) is not connected.
- The rule for the protest sign and the sizes in the table were fixed by the design session; nobody has approved them.

## Files and sources

| Where | What |
| --- | --- |
| `index.html` | The page: styles, the globe's shader and all the logic |
| `data.js` | The cut-down record and the outlines of the eight countries |
| `tex/` | The globe and Mediterranean maps of `../world-1/`, as JPEG |
| `ovr/` | Fifteen sprite sheets, one per act between two countries |
| `src/sheets.py` | Packs an overlay film into a sprite sheet |
| `films/` | Films and two stills, from `../events-1/`, `../events-2/` and `../world-1/` |
| `src/prepare.py` | Writes `data.js` from a record |

Nothing new was brought in from outside. The maps and outlines have the sources and the two licence points listed in `../world-1/README.md`. The fonts are loaded from Google Fonts: Saira Condensed and IBM Plex Sans, SIL Open Font Licence, as in `design/system/`.
