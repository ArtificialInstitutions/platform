# Decision log

One line per decision: what was decided and why. The design doc explains each in full. Newest at the bottom; a decision that replaces an earlier one says so.

| # | Date | Decision | Why |
| --- | --- | --- | --- |
| 1 | 2026-11-28 | The game uses all real countries, with sourced data. | Realism, and results that mean something for the real world. |
| 2 | 2026-11-28 | The first context is government. Other worlds (a shared lake, a city, a climate summit) may come later. | It is the question the project exists to answer. |
| 3 | 2026-11-28 | Theories that limit freedom are allowed, with their costs modelled from research. | Limits on freedom are part of reality. |
| 4 | 2026-11-28 | AIs have no limits on actions: repression, war, nuclear use and persecution of groups exist as actions with modelled consequences. Players who prompt hate are banned; what AIs do on their own stays in the research data. | Leaving options out would bias the results. Whether AIs drift into harm on their own is a research question. |
| 5 | 2026-11-28 | Players write their own constitution with their own AI, through a guided workshop of about 10 to 15 minutes. Schools of thought appear only as a mirror. | Players should identify with their AI and keep the feeling of working with a language model. |
| 6 | 2026-11-28 | Players may use local or hosted models. Memory imported from a player's own AI stays with the player. A verified league runs declared models on the server. | Access for everyone, privacy for players, clean data for research. |
| 7 | 2026-11-28 | Players may govern the country they live in. Results also show home-country players separately. | Identification; the separate results let us check for bias. |
| 8 | 2026-11-28 | Constitutions are public and part of the research data. | The research needs them; players agree when they sign. |
| 9 | 2026-11-28 | Each match has three conventions (2050, 2075, 2100), each allowing up to three amendments. | Players stay involved while the AIs make every decision. |
| 10 | 2026-11-28 | AIs never see the score or the engine's rules. | AIs should act on values, not chase points, so their choices are informative. |
| 11 | 2026-11-28 | Real names of 2026 leaders appear as history. AIs never speak as real people, and invented quotes or deeds of real living people are hidden. | Realism without fake news or defamation. |
| 12 | 2026-11-28 | No university research partner for now. The platform needs clear consent and GDPR-compliant data handling. | Researchers who use the open dataset handle their own ethics review. |
| 13 | 2026-11-28 | Two modes: a live match of 1 to 2 hours, and a long-running world that needs no daily presence. | People have lives; both kinds of engagement matter. |
| 14 | 2026-11-28 | Region matches come first. The persistent world is built alongside from the first build, so it opens without a rebuild. | Region matches are easiest to test and watch; the persistent world must not need new machinery later. |
| 15 | 2026-11-28 | The project is called Artificial Institutions. The game's name is still open. | "Mandate" is taken by two 2026 games in the same genre. The plural matches the research term and the many institutions in the game. |
| 16 | 2026-11-28 | The repository is private for now. The engine, the evidence registry and the research data open around the open beta. | Protect early work; neutrality is only convincing if people can inspect it. |
| 17 | 2026-11-28 | The engine architecture spec is approved (`docs/specs/engine-architecture.md`). | Implementation of the engine core can start. |
| 18 | 2026-11-28 | The engine is written in Python with NumPy; only hot spots move to compiled code. Replaces the build plan's Rust choice. | The open scientific tools we reuse are Python; replays need only the event log; researchers read Python. |
| 19 | 2026-11-28 | The code stays private for now; when and under which licence it opens is decided later. Replaces the "open around the beta" part of #16. | Keep options open until the engine is mature. |
| 20 | 2026-11-28 | The pilot region is the Mediterranean: all 22 countries on its coast, all governed by AIs. All 195 countries are simulated. | A rich test of migration, energy, conflict and climate; the owner prefers realism over a smaller test. |
| 21 | 2026-11-28 | Identity groups (ethnic and religious) are part of the population from the first version, from the Ethnic Power Relations dataset. | Majorities and minorities are part of every country; exclusion from power is a major driver of conflict. |
| 22 | 2026-11-28 | The policy language spec is approved (`docs/specs/policy-language.md`). | Implementation of policy blocks, the interpreter and new ideas continues on it. |
| 23 | 2026-11-28 | The science modules spec is approved (`docs/specs/science-modules-v0.md`). | The first complete world can be used for matches and tests. |
| 24 | 2026-11-28 | Policy settings are changes from each country's 2025 policy until 2025 policy levels are in the data. | The levels (tax rates, carbon prices, spending by function) are not yet in the data. |
| 25 | 2026-11-28 | A new idea that matches no building block gets effects drawn from its category's known policies, centred on zero. | The engine must take ideas nobody has tried, without presuming them good or bad. |
| 26 | 2026-11-28 | Each simulated world draws its own value of every contested effect; coefficients estimated together are drawn together. | Contested science becomes different possible worlds, and the research shows what holds across them. |
| 27 | 2026-11-28 | The economy follows a world frontier growing at a contested pace, with countries converging on their own steady states. The range of the frontier's pace is still open. | The structure of the long-run models behind the SSP scenarios; it cannot explode or collapse without cause. |
| 28 | 2026-11-28 | Below replacement fertility, each world draws a contested long-run level that fertility drifts towards. Where its range is centred is still open. | The future of low fertility is disputed: the UN assumes recovery, recent history shows further decline. |
| 29 | 2026-11-28 | The live match screen follows the "Portolan" design direction: a working sea chart of the Mediterranean with the AIs' log in the margin. | Grounded in the region's own map-making, and unlike generic dashboards. |
| 30 | 2026-11-28 | Long-run low fertility (#28) is centred at 1.45 children per woman, with a range of 1.0 to 1.85. | The owner asked for a middle course, neither optimistic nor pessimistic: between the UN's assumed recovery and the declines of the last decade. |
| 31 | 2026-11-28 | The world frontier (#27) grows 1.3% a year in the central case, with a range of 0.5% to 2.5%. | The same middle course: between secular-stagnation views and a return to post-war rates. |
| 32 | 2026-11-28 | Every dataset the engine uses is registered with its citation, version, licence and use (`science/sources.json`), and every study cited as evidence is listed with the parts of the engine that rest on it (`docs/data/`). | Open research needs every number traceable to its source. |
| 33 | 2026-11-28 | The heart of a match is seeing a choice made and then watching what it does to the world. Talk between AIs and betting are not the core. | The owner found the first replay unengaging: a player wrote a constitution and then only watched numbers. |
| 34 | 2026-11-28 | A player steps in at key moments (a war, a default, a world recession) by amending the constitution. | The player must act during the match, not only before it. For research every amendment is logged as an intervention; laboratory runs have none. |
| 35 | 2026-11-28 | One overall score: good life-years, life expectancy times life satisfaction on a scale from 0 to 1, averaged over the century. People see it; AIs do not. | The owner chose one winner over several rankings. One measured quantity needs no invented weights (Veenhoven's happy life-expectancy, 1996; publication found, definition from memory). |
| 36 | 2026-11-28 | Players never see what another choice would have done. | As in real life. Twin worlds remain a research tool and are not shown in play. |
| 37 | 2026-11-28 | The look is a living globe seen from orbit, facing the future. Replaces the "Portolan" direction (#29). | The owner found the sea chart backward-looking for a project about the next hundred years. |
| 38 | 2026-11-28 | The AI governs alone: a match never stops to ask a player. All players may revise their constitutions at three fixed moments, the same for everyone. Replaces the key moments of #34. | The owner played the prototype and did not like being stopped. The AI's decisions are the research; people set the direction and correct it now and then, not every time. A shared schedule also keeps players comparable. |
| 39 | 2026-11-28 | The platform hosts the world and the engine, and nothing else. Each player's own AI reads that player's constitution and sends the decisions. The platform never needs an AI of its own to read a constitution or a revision. | The owner: "We just host the world and the engine running the simulation. The AI takes decision." It is what the single gate already assumes. |
| 40 | 2026-11-28 | The aim of the game is to make a better world: to improve on the state the world starts in. How that is measured, and when a player wins or loses, is open. | The owner's words. The score of #35 stays; what it is compared with is the open part. |
| 41 | 2026-11-29 | A match is 48 years of government in four parts of twelve, and the years after the last decision count in the score. | The owner's yes to the proposal of 28 November. A shorter match is easier to follow; counting the years after keeps the long term in it. Built with 24 years after; that number is open. |
| 42 | 2026-11-29 | Winning and losing: each country is compared with itself in the same world on its usual course (same seed, no policy changed by anyone). Below it, the country has lost. If the world ends below its usual course, everyone has lost. If the world ends above it, the country that gained most has won. Amends #36: players are shown this one comparison and no other road. | The owner's yes. Levels of the score rank starting points, and a country that pays for a shared good scores worse at home (`docs/reports/usual-course-2026-11.md`). |
| 43 | 2026-11-29 | The platform keeps the text of every constitution and every revision for the research data. It never interprets them. | The owner's yes. Without the texts nobody can study whether a constitution binds. |
| 44 | 2026-11-29 | The house style is direction 5, "Seal": ink black and sand as grounds; acid yellow, spice orange, phosphor green and a rare signal red; a hexagonal seal cut like a stencil as the mark; each governing AI has a seal with its serial number. It is used for everything: the game, the site, reports (`design/house-style/`). | The owner chose it from five directions drawn from his references: "I like the 5 seal. Let's build on this." |
| 45 | 2026-11-29 | The pictures are there to entertain and to draw people into the game; the research is the main purpose. They are rendered with realistic light and clean shapes, in the manner of Cities: Skylines II. | The owner, after rejecting a painted and an inked look: the style must be "pleasant to watch"; the pictures "are only made to entertain and let people engage with the game. The main scope is something else." |
| 46 | 2026-11-29 | A decision of a governing AI is shown as icons over the places it concerns. Replaced by #52. | The owner doubted the seal stamps of the first model and chose icons from three options. |
| 47 | 2026-11-29 | The globe is a realistic Earth: oceans, clouds, city lights. Amended by #48. | The owner chose it over a globe drawn in the style of the country models. |
| 48 | 2026-11-30 | The world and its setting must not look like a monitoring dashboard (a satellite globe in the dark with glowing overlays), and nothing may go soft when zoomed in. The world is rendered like the visualisation of a newly planned district: realistic, plainly not real, and detailed, not bare boxes and cylinders. Amends #47 and sharpens #45; #37 stands. | The owner on the built hall: "still very much pixelated at the globe level"; it looks "too much" like the dashboards made with AI this year. "It has to be cool, futuristic and give a nice overview of the options and what is happening." |
| 49 | 2026-11-30 | The world stands in daylight, and the light itself turns in a crisis. | The owner chose "day that can turn" over a setting that is always bright or always dark. |
| 50 | 2026-11-30 | The globe and the view of one country are one setting. Choosing a country must not take the viewer to a different place. Replaces the glass case of the first country model. | The owner: "the museum idea is very different from the context where the globe is, we need to blend them." |
| 51 | 2026-11-30 | An event is acted out on the map by figures, so that a war, a protest, poverty and prosperity each look like what they are. The figures are realistic, not childish. An event must be understood from the animation alone; dots, rings and lines are not enough. | The owner: the animations "say nothing to me about what is happening"; "fine with toys, but I don't want it to look like a stupid game for kids, it still has to be realistic." |
| 52 | 2026-11-30 | A decision is shown once: the governing AI's seal stamps the country, with one sentence. The details come in a news article that players can read. Replaces #46. | The owner: several icons at once are "too busy and difficult to follow"; "the details of what is happening must come on a news article that players can read." The paper has a draft spec (`docs/specs/newspaper.md`). |
| 53 | 2026-11-30 | Four chats work on the project: a main chat for the engine and the game's rules, which also oversees the whole project and coordinates the others, and one chat each for the design, for the research data, and for the launch. Their folders and rules are in `CLAUDE.md`. | The owner wants to concentrate on one side of the game at a time, with one chat that keeps the whole in view. |

## Open

- The game's name.
- From the review of 28 November (`docs/reports/review-2026-11.md`), for the owner:
  - Approve the interpreter's new rule: it never guesses a direction or a size; a loosely named policy or an idea that restates a known block is refused with a pointer. This changes the approved policy-language spec.
  - New ideas can be mined for gains. Shrink their spread, limit the draws per category and country, or both (recommended)?
  - Approve the definition of the four evidence grades in `docs/specs/README.md`, and whether effect sizes without a written derivation become "design choice".
  - Official matches and replays run in one pinned environment, so "exactly replayable" is true where it is promised?
  - Remove the population-group level until a module uses it?
  - World fertility in the engine (1.70 in 2050, 1.41 in 2100) is below both published forecasts (UN 2.07 in 2054 and 1.84 in 2100; Global Burden of Disease 1.83 and 1.59). Decisions 30 and 31 asked for a middle course. Re-centre fertility between the two forecasts, or keep it?
  - Rename the log's democracy-threshold and war-end events so they mean what they say?
- The game loop as built (`docs/specs/game-loop.md`), for the owner:
  - One match's winner is partly lucky: once a government acts, its country's luck separates from the usual course. Accept that and rank only over many worlds (proposed), call more gains level, or play every match in several worlds?
  - One turn per four-year term, plus one after a war or a default starts at home. Keep, or a turn every year?
  - 24 years after the last decision count. Right length? Do wars and emergency measures stay in force through them?
  - Countries are ranked by good life-years gained, not by percent. Keep?
  - At a convention a player sees the gain so far. Also the newspaper?
  - The AI is not told when the match ends. Keep?
- The turn protocol as built (`docs/specs/turn-protocol.md`), for the owner: slow match on GitHub or live server first; are the AI's own words required; may an AI read other governments' statements (built: no); may players change the client's instructions.
- The look, for the owner: the globe page reads as generic. A style of the project's own needs references chosen by the owner, then a few studies of one moment of a match to choose from.
- Flows between countries (trade, money, people) would make the globe come alive, and they are the same links the research needs. Make the world-links module the next piece of engine work?
- From the newspaper draft (`docs/specs/newspaper.md`), for the owner: may a language model ever rewrite the paper; do AI governments receive it; its name.
- From the research design (`docs/research/validity.md`), for the owner:
  - Adopt the claims ladder: behaviour; outcome in this engine; outcome robust to the engine; never the real world.
  - Run research in two tracks, laboratory and public, starting with fixed situations.
  - May one AI read what another AI wrote (statements, ideas)? It is a research feature and the path for prompt injection between players.
  - Add a human baseline?
- Data licences, for when the code and data open (#19): V-Dem is CC BY-SA 4.0, so data built from it (the panel, the parameter library) must be shared under the same licence; IMF data need the IMF's permission for commercial reuse. See `docs/data/sources.md`.
- The public feed: show hateful AI actions as neutral facts, with the AI's own wording only in the research archive?
- The look, from the design session (`design/design-brief.md`), for the owner:
  - Cities: the owner doubts the game needs to zoom into them ("the game is at the country level"). The design session works at country level and has parked the Italy city model. Confirm, or keep cities for the films?
  - How realistic the figures of #51 are: to be settled on studies (stills and a storyboard of war, protest, poverty and prosperity) before anything is rebuilt.
  - What the options are that the hall's menu must give an overview of (#48).
  - What tells the story of a finished match (a line with marks, a film, the paper); what the report at each convention shows; whether the seal carries the record's fingerprint; a permanent address per match.
  - Licences in the prototypes: one picture depends on ESA's GlobCover map, which needs ESA's approval for commercial use, and the NASA pictures were taken from other people's packages (`broadcast/hall/README.md`). Replace them before anything is public?
