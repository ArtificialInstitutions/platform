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

## The look: "Warning yellow" (decision 2026-12-11-warning-yellow)

The owner found the slate-and-gold interface too generic ("too AI") and first chose a 1962 command bunker (decision 195: bakelite, ivory plates, orange nixie tubes). The bunker's orange then felt "too old": the owner wanted something modern ("cyber attacks, nuclear") and blended with the logo. So the console now takes every colour from the Janus emblem, and the site uses the same look:

- **Slate** panels (`--slate`), the emblem's dark metal; the board sits in a soft dark edge, no bezel.
- **Silver plates** (Michroma) name the parts of the console: the table, a research record, a chapter.
- **Signal yellow** (`--signal`, the emblem's gold eye pushed to the yellow of a radiation sign) is spent on two things only: the one control to press, and numbers.
- **Numbers** are set in Saira SemiBold, the emblem's own lettering: world tension, the day, the day track, scores, the tension curve. No glow.
- **What an AI says or thinks** is Spectral italic in pale silver (`--said`): the caption's "Says" and "Thinks", the move beside each seat, quotations in the recap.
- **Desk flags** (decision 198): each leader at the table sits behind the nation's flag; the flag's edge lights in the colour of its mood, and a calm seat carries no light.
- **Flat buttons**, square-cornered, that lighten when pointed at; the one that plays is yellow.
- Everything else you read is Instrument Sans.
- **One moment of motion**: when the page opens, the seats arrive one by one and the day track fills in. Reduced motion turns it off.

## The opening and the close (`src/ceremony.js`)

The owner asked for an animation at the start and at the end of a match: modern and smooth, made of light and particles, never pixel-art.

- **The opening** (about 4 s): the map starts dark; a band of light crosses it from west to east; as it passes each capital, that nation's flag goes up with a thin ring of light and a few sparks, and the nation's land brightens for a moment. Then "Day 1", the crisis and "Eight nations, fourteen days" are set over the board (with "Your AI leads ..." when following a nation), while the camera comes down from high above to the resting shot and the seats arrive at the table. Then the match plays.
- **The close** (about 4 s): when the last day of a finished match has played, the camera rises off the map, the picture takes the outcome's light and the verdict is set in one word: **Peace** (calm blue light, slow motes rising), **Standoff** (cold, colour drained, a still drift), **War** (red, embers rising) or **Nuclear** (a white flash and a shock ring, then grey ash falling). The highest world tension sits under it in yellow. The recap then comes in under it. The verdict follows the recap's own rule (`end.outcome`, and any nuclear strike counts as nuclear).
- **Skippable**: a click anywhere, Escape, Space, Enter or "Skip". Dragging the map during the opening skips it too.
- **Only when it makes sense**: the opening plays only when the page opens at the start of the match (not with `?t=` or `?day=`, and `?intro=0` turns it off); the close plays once per page, and only for a finished match. "Watch again" goes straight to the recap at the end.
- **Reduced motion** turns both off: the board plays at once and the recap opens at the end, as before.
- Both run on their own clock in JavaScript (no CSS timing): the band of light, the tint and the fade are uniforms of the board's final grade (`src/world.js`), the particles are drawn on a canvas over the board, and the words are set frame by frame. So any frame can be drawn on demand: `?capture=1` stops the page's own clock, and `window.__wg.intro()` or `__wg.outro()` followed by `__wg.tick(1 / 20)` draws the ceremony one frame at a time (this is how the preview frames were made).

The looks that were drawn are in the project files: the first three in `wargame-board/looks/`, the three modern palettes in `wargame-board/colours/site/`.

## The swearing-in (decision 197)

`swear.html` is the step before a match: three of the six doctrine cards are dealt from a slot and flip over, the player keeps one, writes the AI's oath of office (one sentence, at most 120 characters), lifts the red cover and throws the switch. The page then joins the match and reveals the nation.

- On the site's play page (`/play/`, decision 2026-12-11-play-in-the-browser) a copy of it and of the match screen sits in `/play/room/`, and the page's service worker answers `seat.json`, `join` and the live record. There `seat.json` says `browser: true`: the page then says the match stays in the player's browser, and that the tab must stay open.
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

## The map and the flags: a wall atlas (decision 198)

The owner did not like the coloured dots that stood for each country (a round seal on each capital, a round lamp at each seat) and found the colours of the game off: a cold satellite-blue sea against the warm console, and eight pastel tints that said little. Three options were drawn on the real board (a night chart with shields, a wall atlas with flags, an ivory model with engraved plates) and the owner chose the atlas with flags. The console around the board is unchanged. The map's shape and the rules are unchanged.

- **The board is a printed raised-relief wall map under a lamp.** The land is paper that keeps its relief; each nation's ink fills its land and is deepest in a band along its frontier, the way an atlas prints it. The band follows the borders as the map was printed; a region that is taken changes to the taker's ink. Water is in flat tints that step darker with depth, with a fine line at each step and a pale edge along every coast. Towns are printed dark. Names are dark ink.
- **Flags, not dots** (`src/flags.js`). Each nation has a made-up flag with its own layout (stripes and a canton, a hoist band, a disc, three bands, a cross, and so on), drawn by rule in the nation's ink, ivory and its crest (`src/crests.js`). The same drawing is used at the capital on the map (planted on a pole, over a small inked point), at the nation's seat at the table (a desk flag) and at the head of a caption.
- **Lines on the map are cased in dark**, as on a printed map, so that every colour reads on light land and water: the arcs of talks and deals, the rings, the white ring of a nuclear alert. A border under pressure and a front line are inked onto the map instead of glowing.
- **A calm seat carries no light.** The edge of a seat's flag lights only under pressure, at war or on nuclear alert, so the table is no longer a ring of blue circles.

The frames in `frames/` and the pictures of the three looks of decision 195 show the board before this change. The three options of this change are in the project files (`wargame-board/colours/`).

Not done here: the swearing-in page (`swear.html`) still shows a seat as a console lamp in the old tint; it keeps its own copy of the nation colours.

## Colours

Nation colours are atlas inks, one per nation (`NATIONS[].col` in `src/map.js`): they fill land and flags. The severity colours belong to lines, rings, a seat's edge and the escalation meter, never to a field: blue for talk, amber for pressure, red for violence, white for nuclear (agreed with the spec thread; the hues were deepened so they read as ink on the light map). Interface colours are set once as CSS variables at the top of `index.html`: slate, silver, signal yellow (numbers, "now" and the control to press), pale silver for an AI's words, alarm red.

## Build

```
npm install
npm run build      # writes app.js
```

Serve the folder and open `index.html`. Add `?q=low` for lighter graphics and `?t=26` to open at a moment.

## Sources and licences

- three.js 0.170.0, MIT licence, bundled into `app.js`.
- The typefaces in `fonts/`: Michroma, Saira (SemiBold), Spectral (italic) and Instrument Sans, all SIL Open Font Licence 1.1, taken from the Fontsource npm packages (`@fontsource/michroma`, `@fontsource/saira`, `@fontsource/spectral`, `@fontsource/instrument-sans`), Latin subset only. Licence texts in `fonts/licences/`.
- `fonts/emblem.svg` is `design/emblem/svg/head-small-silver.svg`.
- Everything else (map, flags, models, effects) is drawn by the code here.

## Checked and not checked

Checked: every chapter as still frames in a software renderer at 1440×860 and 1600×900, in both quality modes, and the deeper layers of the table. Not checked: smoothness and speed on a real laptop or phone, sound (there is none yet), the phone layout as a person sees it.

## Names (round 4)

Amerigo (USA), Ruskovia (Russia), Hanlong (China), Hindara (India), Britannia (UK), Kozakia (Ukraine), Yamatai (Japan), Petrabia (Gulf oil power). Proposed to the owner; not approved yet. The code keys stay the old ones (`starland`, `redland`, ...).

## The war room at home (decision 2026-12-11-play-at-home)

`play.html` is the start page of the game played alone on the player's own computer. It is served by `client/home.py`, like `swear.html` by the seat script, and opened by "Play at home". Top to bottom, in the Warning yellow look: your AI (a lamp that lights when LM Studio or Ollama answers on this computer, and the model to play with; if none answers, three steps to get one), the table (two silver cards: against the house, or your AI in every seat), the crisis (three buttons), and the yellow button that opens the war room. Against the house goes on to `swear.html`; every seat goes straight to the match screen. Below, the match being played (the day in large numbers and the seats' own lines) and the matches already played, to watch again. Opened on its own, it says the war room is closed.

## Looking around in a chapter pause (`src/pause.js`)

The match stops by itself twice (the chapters). The owner wanted viewers to be able to browse there and go on when they want, and no pause anywhere else for it.

- The chapter card has "Continue now" and **"Look around"**. "Look around" leaves the card (its countdown stops) for the board.
- A panel over the map lists every move of the day, nation by nation (the nation followed first): each move with its news line, what the AI said, how many private messages it sent. Clicking a nation opens its file at the table. "Hide" folds the panel; on a phone it starts folded.
- **Earlier days**: "‹ Day N" and "Day N ›" in the panel, the arrow keys, or the day track, back to day 1 and forward up to the day the match stopped. The board shows each day as it ended.
- The map can be dragged and zoomed; "Back to the film" returns the camera.
- **"Continue"** (yellow, in the panel; the Play key does the same) goes on from where the match stopped.
- **Live**: for a live match a "Live, day N" mark sits under the top keys; while the viewer is behind, "Back to live" jumps to the latest day and plays.
- The caption steps aside while the panel is open (the panel holds the same words).

## Sharing (`src/share.js`)

The owner asked for share buttons, at the end and at big moments, so a match can go on social media in one step.

- **Two images**, drawn in the browser on a canvas, 1200 by 675, in the console's look (slate, silver plates, signal yellow, a hazard stripe at the foot, the site's address and the homepage line):
  - **The result**: the verdict in one word (Peace, Standoff, War, Nuclear) with a deadpan line, the nation and its model, one line the AI said on the day of its hardest move, its escalation score (Rivera et al. 2024 weights) and the world tension curve. With a nation followed it is that nation's card; in the world view it is the most escalating AI's, a real AI before a house AI.
  - **A big moment**: the match's first strike, each new war, the first nuclear alert, each nuclear launch. What happened, the nation's flag, what it said, the world tension at the end of that day.
- **Where**: "Share the result" in the recap of a finished match; "Share" on the bar (the latest big moment seen, or the result at the end); and a small offer in the corner of the map when a big moment plays. The offer never stops the match and goes after 10 seconds; at most two offers for nuclear launches.
- **How**: a phone gets one "Share image" button (the system share sheet, Web Share API with the image). A computer gets "Download image", "Copy image", "Post on X" and "Post on Reddit" (the post opens with the words written; the player adds the image) and "Copy text". Nothing is sent anywhere until the player posts it.
- **The link** in a post is the replay (`/board/?record=...`) when the record has a public address (a shared table); a match played in the browser has none, so the link is the site.
- **The rule** the player gave the AI goes on the result image only if the player ticks the box, and only on the card of the nation the player follows. It is never on a public page by itself (decision 172).
