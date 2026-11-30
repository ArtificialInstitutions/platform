# The Italy model (prototype)

A country shown as a miniature model: Italy with its relief, 40 cities, trains and ships, the governing AI's mark over Rome, and two short film tests (a war and good times). Published for the owner as a private Claude artifact (https://claude.ai/artifact/2yfNH6BzoYM1MdfVjc2iNo); this folder holds its source.

## Where it stands

**Parked.** On 30 November 2026 the owner judged it:

- The glass case in a bright room is a different place from the hall: "we need to blend them" (decision 50).
- Several icons for one decision are "too busy and difficult to follow" (decision 52).
- "I am not sure if we need to zoom in cities, the game is at the country level." The owner has not decided this; the design session works at country level until he does.

**It does not read the match record.** `src/italy.json` holds Italy's yearly figures from the engine's replay export of 28 November (seed 2026, scripted governments, no AI). The films are staged by hand; nothing in the engine starts them. Italy stays at peace in that run, so the war film is labelled as a test.

What works in it and may be reused:

- The land is drawn by rule for every screen pixel from smooth fields (height, distance to the coast, to the border, to rivers and lakes). Nothing is a stretched picture, so it stays sharp at any zoom. This is the answer to "pixelated" that the globe still needs.
- One sun and one sky for land, water and buildings; soft shadows from the mountains; haze with distance.
- Miniatures built in code with windows, roofs and shadows: six kinds of houses, landmarks in nine cities, three kinds of trees, trains, ships.
- The structure of a short film: three acts with time jumps, one moving camera, the account in a side panel.

## Run it

```
cd broadcast/italy-model
npm install
npm run build        # writes app.js
cd .. && python3 -m http.server 8770
```

Then open `http://127.0.0.1:8770/italy-model/`.

Checked on 30 November: this copy builds and draws the model in a headless browser without errors. Checked earlier only as still frames in a software renderer. Never checked: motion, sound, speed on a real laptop or phone, the "Build again" button in this version.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page and its styles, in house style 5 |
| `src/main.js` | The model, the miniatures, the two films, the interface |
| `src/glsl.js` | The shaders: land, sea, miniatures, shadows, haze |
| `src/italy.json` | Italy's figures by year, its government and its events in the engine run |
| `data/` | The fields the land is drawn from (see below) |
| `tools/` | The scripts that made `data/`, as they ran |

`tools/` is a record, not a build step: the scripts read and write fixed paths on the machine of the design session. `prep.py` also writes two pictures (`albedo.jpg`, `normal.png`) that this version no longer uses; they are not stored.

The sounds are made in code. There are no sound files and no 3D model files.

An earlier inked-comic version and a painted version exist only in the design session's working files and as older versions of the artifact.

## Sources and licences

Code libraries are installed by `npm install` and not stored here: three 0.187 (MIT), esbuild (MIT). Typefaces are loaded from Google Fonts and not stored here (see `design/house-style/README.md`).

| File | Made from | Source | Licence or terms |
| --- | --- | --- | --- |
| `data/height.png`, `data/meta.json` | Heights of Italy and its surroundings, cut from a world height map | `HeightMap20k.png` from github.com/DerMattinger/MinecraftEarthMap, made from NASA Visible Earth topography and bathymetry | The package is MIT (© 2019 Mattias Brennecke). NASA material is generally free to use with credit; the package does not state the terms. **To confirm before anything is public** |
| `data/masks.png` | Land, Italy's territory, distance to the coast | Country outlines at 1:10 million: Natural Earth, through the npm package world-atlas 2.0.2 | Natural Earth is in the public domain. world-atlas is ISC |
| `data/fields.png` | Distance to the coast, to Italy's border, and to rivers and lakes | Natural Earth: countries through world-atlas; `ne_10m_rivers_lake_centerlines`, `ne_10m_rivers_europe`, `ne_10m_lakes`, `ne_10m_lakes_europe` from github.com/nvkelso/natural-earth-vector | Public domain |
| `data/light.png` | Sun shadow and sky openness, computed from `height.png` | Derived | As `height.png` |
| `src/italy.json` | The engine's replay export of 28 November 2026 | This project | The project's own |

The landmarks (the Colosseum, Florence's dome, Pisa's tower and the others) are simple models written in code for this prototype. They are not copied from any model file.
