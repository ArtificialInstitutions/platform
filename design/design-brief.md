# Design brief

The record of the game's look: what the owner decided, what was built, how far it was checked, and what is open. State of 30 November 2026. Decision numbers refer to `docs/decision-log.md`.

## In short

- The house style is chosen: direction 5, "Seal" (`design/house-style/`).
- Two prototypes exist: the hall with its globe, and Italy as a miniature model (`broadcast/hall/`, `broadcast/italy-model/`).
- On 30 November the owner judged both. The style of the interface holds. The globe, the events, the country view and the way decisions are shown do not.
- The owner's first step after that verdict: a design system, more elaborate than the house style, that he can use for everything (`design/system/`, decisions 54 to 57). It was first built in the earlier look: black, sand, acid yellow and a hexagon seal.
- The same day the owner chose the logo: an emblem, Janus, with the motto Lex scripta, in slate and silver (`design/emblem/`, decisions 87 to 92), and asked for the design system to be given "the right twist" with it, without starting again.
- That rework is done, in Claude and in `design/system/`: pale stone and slate with silver, one gold thing per view, plates and seams, a rule in nine parts, a round seal. The owner confirmed it as drawn (#100).
- The first studies of the world are drawn (`design/studies/world-1/`, and on a design canvas in Claude): the globe in dark space, the Mediterranean, Italy with a decision, and the four events in three frames each. They wait for his verdict; nothing is rebuilt before it.
- His verdict on them: "Only war is really understandable." He set a method for making an event readable (#117) and it was run for poverty, protest and prosperity (`design/studies/events-1/`): six grey stagings each at four camera heights, named blind by a fresh AI, then two films each in colour. Poverty is lights going out and a petrol queue (#118). The test with ten people is not done.
- Second round, 2 December (`design/studies/events-2/`, #134): the poverty lights film stays as it is. Prosperity was drawn as a change over time, and every staging then read as "getting richer" at every camera height in the blind naming; backwards, the same pictures read as "getting poorer". Five new films, and one film that goes from orbit to a country to each event, with the close film in a plate tied to the place. Still no test with people.
- The world, second study, 2 December (`design/studies/world-2/`): the globe now turns and zooms in a browser and plays a `match-2` record. Decisions are rings, events are marks, a mark opens a plate with the picture, the record's sentence, where the event came from and that the picture is a sign. A fixed table says which change gives which picture. Poverty has two more films (shutters coming down, a factory going cold).
- Between two countries, 3 December (`design/studies/relations-1/`, #166): fifteen stagings and films, one for each way two countries can touch. They are drawn from further away than the events inside a country: two country plates, the border as a seam, a capital on each. Three fresh AIs named fourteen of fifteen as meant; aid read as trade and was redrawn.
- Four pages, 3 December (`design/studies/pages-1/`): the paper on pale stone with a masthead, a lead and columns, a government's own words set apart; eleven currents as identical plates in a shuffled order; the world view as lines of ticks with the country as the gold ball; the stand-in for a marked constitution. The globe page reads `match-6` and every country.
- After the owner's answers (#175, #176, #182), 3 December: the whole world first; the fifteen acts between countries laid on the globe's own land with the globe turned so the pair lies side by side; private acts only for the two involved; the paper page on `match-7` with quotations up front and a film beside the lead only; four new prosperity films (`design/studies/events-3/`); a quieter sign for asking for reports.

## The owner's verdict of 30 November

In his words:

- On the events: "still very similar to each other, just dots connecting"; war, protest, poverty and prosperity "say nothing to me about what is happening".
- On the globe: "still very much pixelated".
- On the country view: "the museum idea is very different from the context where the globe is, we need to blend them".
- On decisions: "too many symbols"; "a bit too busy and difficult to follow".
- On cities: "I am not sure if we need to zoom in cities, the game is at the country level."
- On the whole: it looks "too much" like the monitoring dashboards made with AI this year. "Can we do something more original? It has to be cool, futuristic and give a nice overview of the options and what is happening."

## Decisions that stand

| Subject | Decision | No. |
| --- | --- | --- |
| What the pictures are for | To entertain and to draw people into the game. The research is the main purpose. So: pleasant to watch first | 45 |
| House style | Direction 5, "Seal", for everything | 44 |
| Design system | One style in two volumes: quiet for research and reports, loud for the game and marketing. The ground follows the place. Reworked around the emblem: colours from the emblem, hexagon out, components kept and restyled | 54, 55, 56, 92 |
| The logo | An emblem with detail and the feeling of a science-fiction faction, not a simple sign, and without the letters "AI" | 87, 88 |
| The reworked system | Two volumes: pale stone quiet, slate loud. The ground follows the place. A round seal stamps a decision and a finished match. One gold thing per view. Gold for what is decided, crimson for war and loss, lagoon green for prosperity and gain, ember for unrest and crisis | 100 |
| The emblem | Janus: one head with a human face looking back and a machine face looking ahead, joined by a gold ball. Motto: Lex scripta. Slate and silver, the ball in gold; a light version on pale stone | 90, 91 |
| The old republics | The elections of Venice and Genoa are a hint in the emblem, not a picture: the gold ball, two silver ones, a ring of nine arcs | 89 |
| Country level | The game is shown at country level. No city models | 61 |
| A finished match | Told by the score as a line with marks, a short film on top, and the paper below | 64 |
| At a convention | The player sees the gain so far and the paper of the last twelve years | 67 |
| The seal of a match | Carries the fingerprint of its record | 82 |
| The look of the world | A living globe seen from orbit, facing the future | 37 |
| Rendering | Realistic light, in the manner of Cities: Skylines II. Like the visualisation of a newly planned district: realistic, plainly not real, and detailed. Not bare boxes and cylinders | 45, 48 |
| What it must not be | A monitoring dashboard: a satellite globe in the dark with glowing overlays. Nothing may go soft when zoomed in | 48 |
| Light | Daylight; the light itself turns in a crisis | 49 |
| Around the globe | Dark space, with no glowing lines, halos or overlays; the land in daylight | 101 |
| One setting | The globe and the view of one country are the same place | 50 |
| Events | Acted out on the map by figures, realistic and not childish. Understood from the animation alone | 51 |
| A decision | Shown once: the governing AI's seal stamps the country, with one sentence | 52 |
| The details | A news article that players can read (`docs/specs/newspaper.md` is the engine's draft of the paper) | 52 |
| A match | 48 years (2026 to 2073) in four parts of twelve; conventions in 2038, 2050 and 2062; the 24 years after count in the score | 41 |
| Winning | Each country against its own usual course; a worse world means everyone lost | 42 |

## Working assumptions, not decided

The design session works on these until the owner says otherwise:

- **One thing at a time.** One event, one decision, one sentence on screen.
- **Words for decisions, pictures for consequences.** A policy is abstract; a war is not.
- **Daylight carries a scene.** Dark with glowing lines is what makes a dashboard. In a scene the interface is a few slate plates on the daylight, never a dark screen.
- **Each event has its own direction of movement,** so the four can be told apart at a glance: war goes across a border, a protest gathers and swells, poverty sinks and empties, prosperity rises and lights up.

## Still in force from 29 November

- Sharp at any zoom. Nothing on the map may be a stretched picture.
- Natural land colours.
- A short film is about 25 seconds in three acts (before, during, after), separated by time jumps, then free look.
- Violence is dramatic and clearly stylised: explosions, burning blocks, columns of people leaving. Nothing gory.
- The written account sits in a side panel. Place names only on hover or tap.
- Sound: soft synthetic ambience.
- Laptop first; the phone gets a lighter version later.

The films the owner asked for: war (inside a country, and between two countries); good times (prosperity and advancement, with their costs visible); collapse (default, poverty); world recession; unrest; natural disaster; peace and treaties; short moments for an epidemic and for migration; warming on the globe.

What the engine has today: a civil war per country, a war between two countries (it starts only when a government declares it), and default. It has no events for protest, poverty, prosperity, epidemics, disasters or migration. Which of these the match record can name is asked in `docs/backlog.md`.

## Tried and rejected

| What | The owner's reason |
| --- | --- |
| Flat interface chips on a drawn globe | "Looks very AI" |
| A photo-wrapped globe (first version) | "Pixelated Google Earth" |
| Animations of dots, rings and lines | "Just things popping up"; later "just dots connecting" |
| A logo of thin nested hexagons; ivory, steel and sea-green palettes | "I want it to be coloured" |
| A painted map | Shows its pixels close up |
| Box-shaped miniatures | "Like a Pentium 4 game" |
| A hexagon kaleidoscope as the governing AI | "Not really clear what they are" |
| An inked comic look | "Still not what I'm looking for" |
| Seal stamps scattered on the map, then icons over cities (46) | "Too many symbols" |
| A realistic Earth from satellite pictures (47) | Soft when zoomed; reads as a monitoring dashboard |
| A glass case in a bright room for the country | A different place from the hall |
| Five hexagon marks built on the letters AI | "Now everything is AI"; the letters are "over inflated" |
| Simple marks without letters: a split seal, a half-built portico, a power sign, a meander, a black box; then marks made of balls and pillars | "I don't like any of them" |

## What exists

- **The emblem**: `design/emblem/`. Seventeen files (the seal, the head alone, a plainer head for small sizes, the head beside the name; in silver and gold, slate and gold, and one ink) and the code that draws them. Three emblems were drawn for the owner to choose from; the other two are on the design canvas in Claude.
- **The first studies of the world**: `design/studies/world-1/`. Fifteen stills rendered in Blender: the Earth from orbit in dark space, the Mediterranean at a slant, Italy with the round seal of a decision, and war, protest, poverty and prosperity in three frames each. The land is drawn by rule; borders are seams between country plates; figures are at board scale. The same stills with the interface on a design canvas: https://claude.ai/artifact/WqCYumTbYAczfCAwFtZFsZ
- **Events, first round**: `design/studies/events-1/`. What the record says about poverty, prosperity and protest; references; three sheets of grey sketches; the tables of what a fresh AI took each one for; six films of 5.5 seconds; the test sheet for ten people; what failed.
- **Events, second round**: `design/studies/events-2/`. Six prosperity stagings in three moments at four heights; the blind table; five films; `films/globe-to-events.mp4`, the globe stills joined to the event films.
- **The world, second study**: `design/studies/world-2/`. `index.html` and its files; serve the folder to open it. In Claude: https://claude.ai/artifact/VJcqpkXbDXG7qEcLckzCGx
- **Between two countries**: `design/studies/relations-1/`. Sheets, the blind answers, fifteen films, `src/between.py`.
- **The design system**: `design/system/`, reworked around the emblem. Colours in two themes (stone and slate) with measured contrast, 26 type styles, 20 components, a brand book of fourteen chapters, fourteen icons, the typefaces. The same system is in Claude for the owner to build from.
- **House style 5**, the choice it grew from, with the five directions as drawn: `design/house-style/`.
- **The hall**: `broadcast/hall/`. A realistic Earth in a dark hall, the menu in orbit, Watch mode over 48 years. Kept as a record.
- **The Italy model**: `broadcast/italy-model/`. A miniature with 40 cities and two film tests. Parked.
- **A proposal** on goals, results and the archive: the note `claude/goals-results-archive.md` in the Claude project.

Neither prototype reads the match record; both were built before it existed. Their READMEs say what in them is worth reusing: above all the way the Italy model draws land by rule from smooth fields, which is the cure for "pixelated".

## How far it has been checked

Checked: both prototypes as still frames in a software renderer, on a laptop-sized and a phone-sized screen; that the copies in this repository build and start without errors. The reworked design system: every component as a still frame in both themes, with its typefaces, and the contrast of every text pair.

Not checked: motion and smoothness, sound, speed and memory on a real laptop or phone, the typefaces in the prototypes (the test machine could not load them), the house-style boards. Nobody has yet looked at the reworked design system on a real phone or laptop, and its page in Claude was published without being opened. The first studies of the world were looked at as still pictures by the design session; the design canvas that shows them with the interface was published without being opened.

## First notes from comparable games

The owner asked twice to look at how similar games do it. A first pass, to be continued in the studies:

- **The map itself changes.** In Plague Inc. infected countries fill with red and the disease travels on visible ships and planes. One colour, one meaning. (https://casualgameguides.com/blog/plague-inc-review-aid-1273)
- **A war is a line that moves.** Victoria 3 shows a war as a front along the border that pushes into one country or the other. A front alone was not enough: its makers later added soldiers on the map, so that players see their forces in a place. (https://forum.paradoxplaza.com/forum/threads/victoria-3-dev-diary-23-fronts-and-generals.1497106/, https://forum.paradoxplaza.com/forum/threads/victoria-3-dev-diary-93-military-improvements-in-open-beta.1596396/)
- **A board with pieces.** Civilization VII was made to look like a tabletop game. Its players complain where cities grow out of scale and clutter the map, which supports staying at country level. (https://techradar.com/gaming/consoles-pc/civilization-7-interview-preview-gamescom-art-direction, https://forums.civfanatics.com/threads/does-anyone-else-think-the-map-just-looks-really-unpleasantly-cluttered.694601/)
- **Icons do not explain themselves.** Democracy 4 is a web of icons. Its maker notes that some people dislike that, and a player on its forum writes that he cannot tell what the icons mean by looking. (https://www.positech.co.uk/cliffsblog/2023/02/, https://forums.positech.co.uk/t/my-recommendations-for-improvement-mostly-quality-of-life-items/15398)
- **Lines on a dark map look like a command console.** DEFCON does this on purpose, to feel cold. It is the wrong feeling here. (https://giantbomb.com/wiki/Games/DEFCON_Everybody_Dies)
- **The dashboard look, named.** World Monitor and dashboards like it show a photorealistic Earth with a day and night line and lay events over it. The hall did the same with the same kind of pictures. (https://github.com/koala73/worldmonitor, https://forklog.com/en/?p=106859)

Not yet looked at: how any of them show poverty and prosperity for a whole country, and how realistic figures can stay readable at the size of a country.

## For the other sessions

The design system's themes are now `stone` and `slate`; they were `sand` and `ink`. The colours `acid`, `spice` and `phosphor` and the stencil typeface are gone. Nothing outside `design/system/` loads its files yet, and the two prototypes carry their own copies of the earlier colours, so nothing breaks. A page built from now on uses the new names (`design/system/README.md`). The logo is in `design/emblem/svg/`; the letters "AI" are never used as a logo.

## What comes next

First, from the two events rounds: the test with ten people; then the close views redrawn on the land and in the light of `world-1`, so the plate and the globe look like one world; then the same before-and-after reading tried on poverty (shutters coming down, a factory going cold).

1. Studies for the owner: stills of the world in the new rendering, and a storyboard of war, protest, poverty and prosperity, in the reworked look, as still pictures on one board (#101). First board drawn (`design/studies/world-1/`); next round after his verdict. No build before he has seen them.
2. Rebuild the world and the events to decisions 48 to 52, from the design system, reading a match record (format `match-1`).
3. The news article as a page a player can read.

## Open, for the owner

- How realistic the figures are (51): to be settled on the studies. The first studies show figures at board scale (a tank drawn about a hundred times its size, people a few hundred times) in simple, realistic shapes.
- What the first studies get right and wrong: the look of the world from orbit to a country, the borders as seams, and whether each event is understood from its picture alone.
- The hall's menu must give "a nice overview of the options". What the options are is not written down yet.
- Whether mountains at 3.5 times real height are right.
- Two licence points in the prototypes' READMEs: ESA's GlobCover map limits commercial use, and the NASA pictures were taken from other people's packages.
