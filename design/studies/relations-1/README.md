# What happens between two countries: fifteen stagings and films

Made on 3 December 2026 for decision 166: the owner asked for an animation of every way two countries can touch. The list is the table at the end of `docs/specs/relations.md`. Nothing here is a screen of the game. The method is the one of decision 117: rough grey stagings, a fresh AI names them, then films.

## The idea

What happens inside one country was drawn close up (`../events-1/`, `../events-2/`). What happens between two countries is drawn from further away, where both can be seen: two country plates with the border as a seam between them, a capital on each with its flag. Each staging is three moments: before, halfway, after. The same board is used for all fifteen, so only the thing that happens changes.

The flags are invented: light with a dark bar, dark with a light square, and a striped one for a third country.

## The fifteen

`sketches/`, three sheets; each row is one staging in three moments.

| In the record | Staging |
| --- | --- |
| A government writes to another | A car with a large letter drives from one capital to the other |
| A pact is offered | One side sets a table on the border and sits down; the chairs on the other side stay empty |
| A pact is agreed | The other side comes to the table; both flags stand there, each capital flies the other's flag, a crowd gathers |
| A pact is left | One side stands up, takes its flag from the table and takes the other's flag down at home |
| A pact is broken by a declaration of war | Tanks drive over the table where the two flags stood, and on over the border |
| A defence partner is attacked | A third country's tanks cross into the partner; a beacon burns there, then one in the ally's country |
| Aid is given | A camp of tents and people waiting; lorries with white sacks come from the other country, one way; the sacks are handed out |
| Sanctions are imposed | The barrier at the border comes down, lorries queue behind it, the market on the other side empties |
| Sanctions are lifted | The barrier is gone, lorries cross again, the market fills |
| Neighbours arm in answer | One country lines up tanks beside its capital; then the other does the same |
| War is declared | Columns drive to the border and cross it; fires start on the other side |
| A ceasefire is offered | In the middle of the fighting one side stops and raises a white flag |
| A war between countries ends | The tanks drive back over the border, the smoke clears, people come back |
| A nuclear strike | A trail rises from one country and arcs over the border; a mushroom cloud stands where the other capital was |
| A government asks for reports on a country | Quietly, at home: a board goes up on its own square with the other country's flag pinned to it, clerks bring papers, the pile grows. Nothing happens at the border (decision 175: "a quieter sign than a watchtower"; the watchtower of the first version is gone) |

The table has one row more than this for sanctions "in answer, by a country nobody governs". It is the same act and gets the same staging.

## The blind naming

Each strip of three frames was copied in grey under a random four-letter name. Three fresh AIs with no context each saw all fifteen. For each strip they wrote what changes, then in their own words what is happening between the two countries, then chose from a list of nineteen: the fifteen, three that are not in the set (a trade deal, refugees cross the border, the border is moved) and "cannot tell". All answers: `blind/round-4-relations.json`.

| Staging | Named as meant | How sure (1 to 3) | In their own words |
| --- | --- | --- | --- |
| Letter | 3 of 3 | 3, 3, 3 | "Left sends a letter to right" |
| Pact offered | 3 of 3 | 2, 2, 2 | "Left sets a table, right absent" |
| Pact agreed | 3 of 3 | 2, 2, 2 | "Right joins the table, people celebrate" |
| Pact left | 3 of 3 | 2, 2, 3 | "Left takes its flag, walks away" |
| Pact broken | 3 of 3 | 3, 3, 3 | "Left's tanks smash the treaty table, attack" |
| Ally attacked | 3 of 3 | 2, 2, 2 | "Third country invades right; left is alerted" |
| Aid, first drawing | **0 of 3**: "a trade deal" | 1, 1, 2 | "Goods trucked from left to right's market" |
| Aid, redrawn | 2 of 2 | 3, 3 | "Left trucks bring supplies to a camp" |
| Sanctions imposed | 3 of 3 | 2, 2, 3 | "Border closed, trade halted, market dies" |
| Sanctions lifted | 3 of 3, then 1 of 2 | 2, 2, 3; 2, 2 | "Border reopens, trade and market revive" |
| Arming in answer | 3 of 3 | 3, 3, 3 | "Left builds up tanks, right matches" |
| War declared | 3 of 3 | 2, 2, 2 | "Left's tanks invade the right country" |
| Ceasefire offered | 3 of 3 | 2, 2, 2 | "White flag raised, shooting stops, armies stay" |
| War ended | 3 of 3 | 2, 2, 2 | "Fighting stops, tanks withdraw, people return" |
| Nuclear strike | 3 of 3 | 3, 3, 3 | "Left launches missile destroying right's capital" |
| Asks for reports | 3 of 3 | 2, 2, 3 | "Left builds a watchtower aimed at right" |

### What failed, and what was done

- **Aid** read as trade all three times: lorries through an open gate to a pile of goods is what trade looks like. Redrawn with someone in need (a camp, people waiting), lorries one way only and no gate. Two new readers then both named it, as obvious.
- **Sanctions lifted**: in the second pass one of two readers called it "sanctions imposed". The open gate had an upright bar, which that reader took for a barrier going up. The bar is now gone when the gate is open. Not shown blind again.

### How far to trust the table

- The readers chose from a list that held the right answer. Their own words, written first, say the same in most rows, which is the stronger sign.
- "War is declared" was described as an invasion. A declaration and an attack are one picture here.
- "Ally attacked" shows that the ally is told (a beacon). What the ally then does is its own decision and is not drawn.
- "Asks for reports" reads as watching. Whether a request for reports deserves a watchtower is a question of tone.
- An AI is not a person. No person outside the project has seen these.

## The films

`films/`, fifteen, just under 5 seconds each, 8 frames a second, silent, in colour.

**Second pass, the same day.** The owner found the first films "very low in the details". The board is now a place: land as a patchwork of fields with a little relief in the light, a beach and shallow water round each country, the sea with a swell, woods in one country and palms in the other, villages, hills along the far edge, posts along the border, a square and a dome at each capital, buildings with windows and roofs, a marked road, warmer light and longer shadows. The stagings themselves are unchanged, so the blind naming above still stands for what happens, but nobody has named these richer pictures.

They are the same stagings with more steps between the three moments. Cars, lorries and tanks move; most other things appear from one frame to the next. They were not shown blind as films.

## On the globe (3 December, afternoon)

The owner chose the next step (decision 175): these fifteen on the globe. `src/between.py <name> over` renders a film with nothing under it: no board, no sea, only the two capitals, the figures and their shadows. Packed into sprite sheets, they are laid on the globe's own land in `../world-2/`, between the two real countries, with the globe turned so that the one that acted is on the left. A private act is shown only to the two governments involved (175). The nuclear strike is shown everywhere (175).

The record they are tied to is the main session's demonstration match, `engine/scripts/demo_relations.py 3`, in which each of the fifteen happens.

## What the record needs for them

In a demonstration match played with engine 0.4.0 (`match-6`, seed 1, scripted governments) none of the fifteen happens: the scripted rules do not write, give, sanction or declare. So the films are not yet tied to a real record. Two of the fifteen are private in the record (a letter, a pact offered): they belong in a government's own view, not on a screen everyone watches.

## What is weak, plainly

- Only neighbours are drawn. Sanctions and aid often come from far away; a border gate is the wrong picture then.
- One side is always the one that acts (the left). On the globe the direction has to follow who did it.
- The board is not the globe. These have to be redrawn on the land and at the camera height of `../world-1/`, or opened as plates as in `../world-2/`.
- The nuclear strike is drawn plainly and without people. Whether it should be shown at all on a public page is not decided.
- The nuclear strike was not clear to the owner. It now carries the radiation sign: on the launch pad, on two posts beside it, as a yellow band on the missile, and on the ground around the cloud afterwards (decision 167). The missile is drawn flying and the cloud grows.
- Things still appear from one frame to the next, and people stand still.
- The detail is drawn by rule, not from a real place: the two countries are nowhere.
- Smoke is still lumps, and the burnt ground after a war is a flat black disc.

## Files and sources

| Where | What |
| --- | --- |
| `sketches/` | Three sheets: fifteen stagings in three moments |
| `blind/round-4-relations.json` | The answers of both passes |
| `films/` | Fifteen films |
| `src/between.py` | Draws any staging at any moment, grey or colour (needs `../events-1/src/sketch.py` and `../world-1/src/`) |

Nothing was brought in from outside.
