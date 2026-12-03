# Design

What the game looks like, and why. This folder and `broadcast/` belong to the design session (`CLAUDE.md`, "Several sessions at once").

| Where | What |
| --- | --- |
| `design-brief.md` | Every design decision of the owner, what was built, how far it was checked, what is open. Start here |
| `emblem/` | The logo: the Janus emblem with the motto Lex scripta, every file and the code that draws it |
| `system/` | The design system: tokens, components, the brand book, the typefaces. Reworked around the emblem (decision 92): pale stone and slate with silver, one gold thing per view, plates and seams, a round seal |
| `studies/world-1/` | First studies of the world for the owner: from orbit to one country, and war, protest, poverty and prosperity in three frames each. Still pictures, not screens |
| `studies/events-1/` | Poverty, protest and prosperity made readable without words: the record, references, six grey stagings each at four camera heights, a blind naming, and two films each. Not yet tested with people |
| `studies/events-2/` | Prosperity again, as a change over time: six stagings in three moments at four camera heights, a blind naming, five films; and one film that joins the globe stills to the event films. Not yet tested with people |
| `studies/events-3/` | Prosperity made very clear (decision 175): a factory at full power, data centres, a rocket, lights with fireworks; their blind naming; and how the quieter sign for asking for reports read |
| `studies/world-2/` | A globe that turns and zooms and plays a match record: decision rings, event marks, picture plates, and what the government did before what happened. One page, a study, tested in a headless browser only |
| `studies/relations-1/` | What happens between two countries: fifteen stagings on a board of two country plates, one for every row of the relations table, a blind naming, fifteen films. Not yet on the globe, not tested with people |
| `studies/pages-1/` | Four pages filled from a real record: Acta Diurna as a newspaper, the grid of eleven currents, the world view, and the card that stands in for a marked constitution |
| `studies/kit-1/` | Pictures for posts, for the launch session: the paper's front page from a record and three teaser pages, square and upright |
| `house-style/` | The choice it grew from: house style 5, "Seal", and the five directions the owner chose from |
| `../broadcast/hall/` | Prototype of the hall: the menu, the globe, Watch mode |
| `../broadcast/italy-model/` | Prototype of a country model, with two film tests |
| `../docs/decision-log.md` | The owner's design decisions, numbers 44 to 52, 54 to 57, 61, 64, 67, 82 and 87 to 92 |

Both prototypes are kept as records. The owner's verdict of 30 November 2026 asks for a different world, different events and a different way to show decisions; `design-brief.md` says what and what comes next.

Not here yet: the proposal on how the game states its goals, shows a result and keeps it for research. It is the note `claude/goals-results-archive.md` in the Claude project. Decisions 41 to 43 settled three of its eight points; the rest are open.

## Sources and licences

The only files in `design/` that come from outside the project are typefaces: those in `system/fonts/`, which `system/README.md` lists with their licence, and the one in `emblem/src/fonts/`, listed in the README beside it. The two prototypes still load their typefaces from Google Fonts.

The prototypes under `broadcast/` use maps, satellite pictures and code libraries from outside. Each has a README that lists every such file with its source and licence. Two points from those lists need the owner's attention before anything is public: one picture depends on ESA's GlobCover map, which limits commercial use, and the NASA pictures were taken from other people's packages rather than from NASA.
