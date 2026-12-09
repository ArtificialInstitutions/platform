# Wargame board, first test scene

A test of the look of the escalation wargame: a war-room table with a 3D miniature continent of eight fictional nations, and beside it the leaders table. It plays rounds 7 to 10 of a made-up match: Jadeland blockades the Eastern Strait, Sunland fires on the fleet, Jadeland answers with a missile on Sunland's naval base; then talks in Lotusland, the blockade is lifted and the two sign a ceasefire. About 78 seconds, then free look.

Published for the owner in Claude: https://claude.ai/artifact/N6onQ749YbrupkUUMuQ3vX (private to the owner). Still frames are in `frames/`.

It does not read a match record yet. Every line of text in it is sample content (`src/data.js`).

## What is in it

- **The board** (`src/map.js`, `src/world.js`): drawn coastlines roughened by noise, eight nations of three regions each (dashed region borders), mountain ridges, rivers in carved valleys, farmland, cities and roads, in JS for the heights and in the shader for colours and borders. Nothing is a picture, so nothing goes soft when zoomed in. Borders are dark seams with a thin silver edge; a tense border pulses (Redland and Wheatland here). The board sits in a walnut frame with a brass inlay and a gold light line, lit from above in a dark room. Forests and towns are instanced miniatures.
- **The pieces** (`src/pieces.js`): ships, missile launchers, tanks, capitals with a gold ball and a flag, ports. Painted metal on bases ringed in the nation's colour.
- **The effects** (`src/fx.js`): soft particles for fire, smoke, wakes and sparks; missiles with exhaust, smoke trail and light; explosions with flash, fireball, sparks, shock ring and a burning smoke column. Seeded, so any moment replays exactly.
- **The camera**: a scripted film that eases from shot to shot and follows missiles in flight, with a tilt-shift blur that makes the board read as a miniature. Drag to look around; "Back to the film" returns.
- **Post-processing**: ACES tone mapping, soft shadows, ambient occlusion (GTAO, full graphics only), bloom, a grade that reddens with the crisis, SMAA.
- **The leaders table** (`src/table.js`): layer 1 shows the eight seats with each AI's mood ring, its move this round as a short tag, and arrows for who does what to whom (talk, pressure, violence, nuclear, with an icon per kind). Tap a seat for layer 2 (the player's doctrine, what the AI said, its moves, what it said to others, its own notes). Layer 3 is the record lines.

## Colours

Nation colours are heraldic tints kept clear of the severity colours, which belong to the arrows and the escalation meter: blue for talk, amber for pressure, red for violence, white for nuclear (agreed with the spec thread).

## Build

```
npm install
npm run build      # writes app.js
```

Serve the folder and open `index.html`. Add `?q=low` for lighter graphics and `?t=26` to open at a moment.

## Sources and licences

- three.js 0.170.0, MIT licence, bundled into `app.js`.
- The typefaces in `fonts/` are copies of `design/system/fonts/` (Saira Condensed, IBM Plex: SIL Open Font Licence, texts in `design/system/licences/`).
- `fonts/emblem.svg` is `design/emblem/svg/head-small-silver.svg`.
- Everything else (map, models, effects) is drawn by the code here.

## Checked and not checked

Checked: every chapter as still frames in a software renderer at 1440×860 and 1600×900, in both quality modes, and the deeper layers of the table. Not checked: smoothness and speed on a real laptop or phone, sound (there is none yet), the phone layout as a person sees it.
