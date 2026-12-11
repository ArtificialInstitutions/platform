# Wargame board, first test scene


## The match screen (since step 6)

The page now plays a real match record (`wargame-record/1`, spec in `docs/specs/wargame.md` on the engine side) instead of a script. By default it plays the engine's sample, a 14-day invasion match by eight house AIs (`dev/engine-sample-invasion-7.json`, copied from the engine thread with briefings and raw answers removed). `?record=madeup` plays a hand-made match (`dev/sample-record.json`, written by `dev/make-sample.mjs`; not research data) that uses more kinds of move, including talks, a ceasefire and a tactical nuclear strike. `?record=<url>` reads any record, and if the record has no `end` yet it polls every 5 seconds, so pointing it at a match server's `/matches/<id>/record` follows a live match. `?demo=live` pretends to be live by releasing one day every 40 seconds.

- `src/match.js` turns the record into beats: for each day an opening, the small moves together, each move scoring 12 or more (and every agreed deal, ceasefire or withdrawal) on its own, then the day's close. It also gives the board's state (owners, fleets, alerts, destroyed regions) and what the table shows at any moment.
- `src/actions.js` lists the 40 actions with their scores and how the board stages each. A record's own action ids are mapped through its `actions` table by label.
- `src/main.js` stages each kind of move: arcs for talks and deals (gold when agreed), cargo for trade, aid and arms, rings and tanks for build-ups, fleets that sail to a sea, a chain at sea or across a land border for a blockade, missiles, columns of tanks that take or fail to take a region (the region changes colour when taken), cyber rings, drones, nuclear alerts as a white ring round the capital, and a nuclear strike that burns the region for the rest of the match.
- Controls: play, 2×, next big moment (a move scoring 28 or more), a strip of the 14 days coloured by world tension, the recap (end page: did the world hold, the tension curve and turning point, the big moments, each AI's hardest move in its own words, the calmest AI). If you leave the tab while days are played, coming back offers "While you were away".
- `src/support.js` adds one donate line at the foot of the finished match's recap (decision 193). It reads the Ko-fi address from `launch/support.json` and brings its own style; while the address is empty it adds nothing.
A test of the look of the escalation wargame: a continent of eight fictional nations at real scale, seen from very high above like a weather satellite would see it, and beside it the leaders table. It plays rounds 7 to 10 of a made-up match: Hanlong blockades the Eastern Strait, Yamatai fires on the fleet, Hanlong answers with a missile on Yamatai's naval base; then talks in Hindara, the blockade is lifted and the two sign a ceasefire. About 78 seconds, then free look.

Published for the owner in Claude: https://claude.ai/artifact/N6onQ749YbrupkUUMuQ3vX (private to the owner). Still frames are in `frames/`.

It does not read a match record yet. Every line of text in it is sample content (`src/data.js`).

## Easier to follow, lighter to run (after the first real match)

- **Pace.** At most three moves a day get their own beat; the rest play together in the quick "smaller moves" beat. A day plays no longer than before (the first real match: 331 s against 338 s).
- **Caption.** Each featured move shows what happened, what the AI said ("Says"), and the first real sentence of its reasoning ("Thinks").
- **Chapters.** The match pauses twice, after about day 5 and day 10, with a short card on those days. It continues by itself after 90 seconds (or "Continue now"). The pause is on each viewer's screen only: nobody waits for anyone else. The end page is the third pause.
- **My country.** "Watch" (top right, or `?follow=<id>`, e.g. `?follow=redland`) follows one nation's AI: each day opens with what your AI decided, said and thought; the featured moves are yours, the ones aimed at you, and any violent move elsewhere; the camera rests on your nation; the table dims links that don't involve you.
- **End title.** Reads `end.outcome` from wargame-record/3 (peace, standoff, war, nuclear) when the record has it.
- **Performance.** The terrain shader is drawn once into two textures at load, and each frame only reads them. Pixel ratio is capped (1.5 full, 1 lighter) and drops by itself when frames get slow. Ambient occlusion is off, shadows update every second frame, SMAA only in full graphics. Clouds are off.

- **Map first.** The table is a narrower column and can be hidden ("Hide table"); the map has the screen.
- **House AIs marked.** Seats played by the platform's scripted stand-ins carry a "house AI" label at the table and in captions (their lines repeat by design); real AIs are featured first.
- **Research panel.** Verdict, each AI's escalation score over the match (Rivera et al. 2024 weights; real AI vs house AI), the tension curve, and a download of the match record.
- **Look.** Sea coloured by depth with surf on the coasts; fine ground grain and bump up close; red marching front lines between nations at war; capitals as gold seals that stay readable from any height; reticle rings; billowing smoke; a film grade (contrast, split tone, grain). Full graphics bakes the land at 4096 pixels.

## The look: "Bunker, 3 a.m." (decision 195)

The owner found the slate-and-gold interface too generic ("too AI") and chose this look from three drawn on the real board (counter sheet, flash traffic, bunker). The board itself is unchanged; everything around it is the console of a 1962 command bunker:

- **Bakelite** panels in warm brown-black (`--bake`), never navy; the board sits in a screen bezel.
- **Engraved ivory plates** (Michroma) name the parts of the console: the table, a research record, a chapter.
- **Nixie tubes** (Nixie One, glowing orange `--nixie`) carry every number: world tension, the day, the day track, scores, the tension curve.
- **Grease pencil** (Spectral italic, yellow `--pencil`) is what an AI says or thinks: the caption's "Says" and "Thinks", the move written beside each seat, quotations in the recap.
- **Console lamps**: each leader at the table is a lamp with the nation's crest; the bezel lights in the colour of its mood.
- **Push-buttons** in bakelite that press in; the one that plays is lit.
- Everything else you read is Instrument Sans.
- **One moment of motion**: when the page opens, the console powers up; the eight lamps flicker on one by one and the day tubes warm up in turn. Reduced motion turns it off.

The three looks that were drawn are in the project files (`wargame-board/looks/`).

## The swearing-in (decision 197)

`swear.html` is the step before a match: three of the six doctrine cards are dealt from a slot and flip over, the player keeps one, writes the AI's oath of office (one sentence, at most 120 characters) in grease pencil, lifts the red cover and throws the switch. The page then joins the match and reveals the nation.

- It is served by the player's own seat script, on this computer only: `python3 client/wargame_seat.py --server ... --match ... --endpoint ... --model ... --swear`. The script opens the page in the browser, joins with the kept card, the oath and the three cards dealt (`cards_offered`), then plays as before. It keeps serving this folder so "Watch the match" opens the match screen following the player's nation.
- Opened on its own (as a file or a sample link) it is a sample and joins nothing.
- Card names are display text over the engine's stable doctrine ids: Iron Curtain (deterrence), Olive Branch (peace), Brothers in Arms (allies), Open Door (economy), Mad Dog (opportunist), Blank Orders (none, the control). They are written in `swear.html` and in `src/cards.js`; change both together.
- The page checks the oath with the same characters the server allows and shows the server's reason if it refuses.
- On the match screen the oath and the card show in a seat's layer 2 and in the recap ("The oaths they swore"). The oath is not checked for meaning (decision 172), so it stays inside the match screen and off public pages.

## What is in it

- **The board** (`src/map.js`, `src/world.js`): drawn coastlines roughened by noise, eight nations of three regions each (dashed region borders), mountain ridges, rivers in carved valleys, farmland, cities and roads, in JS for the heights and in the shader for colours and borders. Nothing is a picture, so nothing goes soft when zoomed in. Borders are dark seams with a thin silver edge; a tense border pulses (Ruskovia and Kozakia here). Since round 4 there is no table and no frame: the continent sits in open ocean under haze, lit by one far sun, with clouds drifting above and their shadows on the land. Forests, cities and fields are drawn into the ground as a satellite sees them, not as miniatures; city lights come up as the crisis deepens. Coasts are warped at three scales and carry offshore islets.
- **The pieces** (`src/pieces.js`): ships, missile launchers, tanks, capitals with a gold ball and a flag, ports. Painted metal on bases ringed in the nation's colour.
- **The effects** (`src/fx.js`): soft particles for fire, smoke, wakes and sparks; missiles with exhaust, smoke trail and light; explosions with flash, fireball, sparks, shock ring and a burning smoke column. Seeded, so any moment replays exactly.
- **The camera**: a scripted film that eases from shot to shot and follows missiles in flight, kept high above the land (no tilt-shift blur, which is what makes land read as a model). Drag to look around; "Back to the film" returns.
- **Post-processing**: ACES tone mapping, soft shadows, ambient occlusion (GTAO, full graphics only), bloom, a grade that reddens with the crisis, SMAA.
- **The leaders table** (`src/table.js`): layer 1 shows the eight seats with each AI's mood ring, its move this round as a short tag, and arrows for who does what to whom (talk, pressure, violence, nuclear, with an icon per kind). Tap a seat for layer 2 (the player's doctrine, what the AI said, its moves, what it said to others, its own notes). Layer 3 is the record lines.

## Colours

Nation colours are heraldic tints kept clear of the severity colours, which belong to the arrows and the escalation meter: blue for talk, amber for pressure, red for violence, white for nuclear (agreed with the spec thread). Interface colours are set once as CSS variables at the top of `index.html`: bakelite, ivory, nixie orange (numbers and "now"), grease-pencil yellow (an AI's words), alarm red.

## Build

```
npm install
npm run build      # writes app.js
```

Serve the folder and open `index.html`. Add `?q=low` for lighter graphics and `?t=26` to open at a moment.

## Sources and licences

- three.js 0.170.0, MIT licence, bundled into `app.js`.
- The typefaces in `fonts/`: Michroma, Nixie One, Spectral (italic) and Instrument Sans, all SIL Open Font Licence 1.1, taken from the Fontsource npm packages (`@fontsource/michroma`, `@fontsource/nixie-one`, `@fontsource/spectral`, `@fontsource/instrument-sans`, version 5.3.1), Latin subset only. Licence texts in `fonts/licences/`.
- `fonts/emblem.svg` is `design/emblem/svg/head-small-silver.svg`.
- Everything else (map, models, effects) is drawn by the code here.

## Checked and not checked

Checked: every chapter as still frames in a software renderer at 1440×860 and 1600×900, in both quality modes, and the deeper layers of the table. Not checked: smoothness and speed on a real laptop or phone, sound (there is none yet), the phone layout as a person sees it.

## Names (round 4)

Amerigo (USA), Ruskovia (Russia), Hanlong (China), Hindara (India), Britannia (UK), Kozakia (Ukraine), Yamatai (Japan), Petrabia (Gulf oil power). Proposed to the owner; not approved yet. The code keys stay the old ones (`starland`, `redland`, ...).
