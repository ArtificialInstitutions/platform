# Events, second round: prosperity as a change over time, and the globe joined to the events

Made on 2 December 2026, after the owner said of the first round (`../events-1/`): keep going with the rest, and leave the light as it is for poverty (decision 134). Nothing here is a screen of the game. The sketches are grey boxes on purpose; the films are a first pass in colour over the same boxes.

The poverty films of the first round are not touched. No new film uses lights.

## What was wrong after the first round

Prosperity had no sign that read at every camera height. As single pictures, cranes read as building work, new houses as an ordinary day, full shops as a market.

## The idea tested here

In the record, prosperity is a slow rise: income per person reaches 1.5, 2, 3 or 4 times its 2025 level. A single picture cannot show a rise. So each staging is drawn three times, before, halfway and after, and the viewer judges the change.

## The six stagings

`sketches/`, one sheet each: rows are the camera heights (street, district, city, country), columns are before, halfway, after.

| Staging | Before | After |
| --- | --- | --- |
| Skyline | A block of low old buildings | Frames and cranes, then a cluster of glass towers |
| Shop street | Every shutter down, three people | Every shop open, awnings and tables out, a full street |
| Factory | A cold shed and an empty yard | Steam from the chimney, lorries, a full car park, a second shed |
| Road | A bare track and an empty plot | A wide marked road full both ways, a big store with a full car park |
| New homes | A field with five houses | Rows of houses with gardens, trees and a car at each |
| Port | A few containers, one crane, one ship | Full stacks, four cranes, four ships |

## The blind naming

Each strip of three frames was copied in grey under a random four-letter name. Two fresh AIs per camera height, eight in all, each with no context, saw the eight strips of one height: the six stagings, and two controls, the shop street and the factory with the frames in the opposite order. For each strip they wrote what changes and chose one of: war, protest, getting poorer, getting richer, natural disaster, building work and nothing more, nothing changes, cannot tell; and said how sure they were (1 a guess, 2 fairly sure, 3 obvious). The full answers are in `blind/round-3-prosperity-over-time.json`.

Both viewers gave the same answer in every cell but one, so one answer is shown per cell.

| Staging | Street | District | City | Country |
| --- | --- | --- | --- | --- |
| Skyline | richer 2 | richer 2 | richer 2 | richer 2 |
| Shop street | richer 2 | richer 2 | richer 2 | richer 1 and protest 1 |
| Factory | richer 2 | richer 2 | richer 2 | richer 2 |
| Road | richer 2 | richer 2 | richer 2 | richer 2 |
| New homes | richer 2 | richer 2 | richer 2 | richer 2 |
| Port | richer 3 | richer 2 | richer 2 | richer 2 and 3 |
| Control: shop street backwards | poorer 2 | poorer 2 | poorer 2 | poorer 1 |
| Control: factory backwards | poorer 2 | poorer 2 | poorer 2 | poorer 2 |

### What this says

- Shown as a change, every staging read as a place getting richer at every height. In the first round, as single pictures, none did.
- The same pictures in the opposite order read as a place getting poorer. So the viewers read the direction of the change, not the objects. This also gives poverty two more signs for free: shutters coming down, and a factory going cold.
- The port is the only one a viewer called obvious.
- The shop street is the weakest from far away: from country height a growing crowd was once taken for a protest.

### How far to trust the table

- "Getting richer" was on the list the viewers chose from. A free answer is harder. One viewer noted that the skyline, the road and the new homes could also be called building work.
- Each viewer saw a staging and its backwards control side by side, which points at direction as the thing to judge.
- Three frames are not a film. Nobody has judged the motion.
- An AI is not a person. The test with ten people (decision 117) is still the one that counts, and it is not done.

## The films

`films/`, 5.5 seconds each, 12 frames a second, silent, in colour, clear daylight.

| Film | What happens |
| --- | --- |
| `prosperity-skyline.mp4` | Old blocks give way to frames and cranes, then towers |
| `prosperity-shop-street.mp4` | Shutters go up one by one and the street fills |
| `prosperity-factory.mp4` | The yard fills, the chimney steams, a second shed goes up |
| `prosperity-road.mp4` | A track becomes a full road; a store is built and its car park fills |
| `prosperity-new-homes.mp4` | Houses spread over a field |

The port film of the first round (`../events-1/films/prosperity-port.mp4`) already shows the port filling and stands as the sixth.

These five were not shown blind as films; only their grey strips were.

## The globe joined to the events

`films/globe-to-events.mp4`, 41 seconds: the Earth from orbit, the Mediterranean, Italy with the seal of a decision; then war in three stills from country height; then poverty, protest and prosperity, each as the country still with a close film in a slate plate tied by a line to the place, a year plate and one sentence.

It is put together flat from the stills of `../world-1/` and the films of both rounds (`src/reel.py`); nothing was rendered again. It answers one question: how a sign that only reads close up can sit on a globe seen from far. The answer drawn is a plate that opens on the place. War needs no plate.

The places, years and sentences are examples, not taken from a match.

## What is weak, plainly

- No person outside the project has seen any of this.
- Things appear from one frame to the next; nothing is built up smoothly. People stand still.
- The films still show signs the engine does not compute (towers, shops, factories, traffic, houses) for a figure it does (income rose). The question to the research session in the backlog stands.
- The globe is still pictures. It does not turn and cannot be touched; the film only moves across them.
- In the joined film the close view is grey boxes beside the drawn land of the stills, so the two do not look like one world yet.
- The first frame of the poverty lights film still reads as a sunlit city. It is left as it is (decision 134).

## Files and sources

| Where | What |
| --- | --- |
| `sketches/` | Six sheets, one per staging: four heights by three moments |
| `blind/` | The question asked and every answer |
| `films/` | Five prosperity films and the joined film |
| `src/rise.py` | Draws a staging at any moment and height, in grey or colour (needs `../events-1/src/sketch.py` and `../world-1/src/`) |
| `src/reel.py` | Puts the joined film together |

Nothing new was brought in from outside. The lettering in the joined film is Saira Condensed and IBM Plex Sans, both under the SIL Open Font Licence, as listed in `design/system/`. The stills come from `../world-1/`, whose README lists the map sources and the two licence points still to confirm before anything is public.
