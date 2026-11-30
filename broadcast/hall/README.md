# The hall (prototype)

The first screen of the game as the design session built it up to 29 November 2026: a hall with the Earth at its centre, the menu in orbit around it, and a Watch mode that replays a match on the globe. Published for the owner as a private Claude artifact (https://claude.ai/artifact/JGNheLU3naEMnDBrJcbwX2); this folder holds its source.

## Where it stands

**Kept as a record. It will be rebuilt.** On 30 November the owner judged it:

- The event animations "say nothing to me about what is happening": they are dots, rings and lines, and they all look alike.
- The globe is "still very much pixelated": the land is a satellite picture and goes soft when zoomed in.
- The globe and its surroundings look "too much" like the monitoring dashboards made with AI in 2026.

Decisions 48 to 52 in `docs/decision-log.md` say what replaces it.

**It does not read the match record.** It was built before the record existed. It reads its own `match.json`, made on 29 November from the engine's replay export (seed 2026, eight scripted governments, no AI). Connecting the screens to a `match-0` record is on the backlog.

What works in it and may be reused:

- The coast is drawn from map data as a smooth distance field, so it stays a clean line at any zoom. Land and sea colours are kept in separate pictures so neither bleeds into the other.
- Country outlines sit on the surface and are dropped where they follow a coast.
- Watch mode: the year, the four parts of a match, the three conventions on the bar, one event at a time with what happened, why, and what followed.
- The interface in house style 5 (`design/house-style/`).

## Run it

```
cd broadcast/hall
npm install
npm run build        # writes app.js
cd .. && python3 -m http.server 8770
```

Then open `http://127.0.0.1:8770/hall/`. Served from `broadcast/`, the link "Open the Italy model" in Italy's panel leads to `broadcast/italy-model/` (build that one too).

Checked on 30 November: this copy builds and starts in a headless browser without errors. Never checked: motion and speed on a real laptop or phone, memory on a phone, the typefaces.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page and its styles |
| `src/main.js` | Everything else: the hall, the globe's shaders, the menu, the events, Watch mode |
| `geo.json` | The 22 Mediterranean countries (outline, centre, neighbours, sample points) and the world's borders |
| `match.json` | The match that Watch mode replays: yearly figures per country, 75 events with their accounts, the eight scripted governments |
| `tex/` | The globe's pictures (see below) |
| `tools/` | The scripts that made `geo.json`, `match.json` and `tex/`, as they ran |

`tools/` is a record, not a build step. The scripts read and write fixed paths on the machine of the design session. Two inputs of `prep_earth.py` (`relief-h.png`, `relief-n.jpg`) were made earlier by a script that was not kept. Making the data rebuildable from the repository is on the backlog.

## Sources and licences

Code libraries are installed by `npm install` and not stored here: three 0.187 (MIT), d3-geo 3 (ISC), esbuild (MIT). Typefaces are loaded from Google Fonts and not stored here (see `design/house-style/README.md`).

Every file below was made from material brought in from outside.

| File | Made from | Source | Licence or terms |
| --- | --- | --- | --- |
| `tex/land.jpg`, `tex/sea.jpg` | The day picture `earth-blue-marble.jpg`, with land and sea separated | Example pictures of the npm package three-globe 2.45.6 | The package is MIT (© Vasco Asturiano). The picture is NASA's Blue Marble by its name; the package does not state its origin. **To confirm before anything is public** |
| `tex/pack.jpg`, green channel | The night picture `earth-night.jpg` | Same package | Same |
| `tex/clouds.jpg` | `example/clouds/clouds.png` | Same package | Same. Origin not stated in the package |
| `tex/pack.jpg`, red channel | Distance to the coast, from land outlines at 1:10 million and large lakes | Natural Earth, through the npm package world-atlas 2.0.2 (`land-10m.json`) and `ne_10m_lakes.geojson` from github.com/nvkelso/natural-earth-vector | Natural Earth is in the public domain. world-atlas is ISC |
| `tex/pack.jpg`, blue channel; `tex/nrm.jpg` | A height map of the world and the relief shading made from it | Made early in the design session from a NASA-derived height map; it matches three-globe's `earth-topology.png` most closely. The script was not kept | As for the day picture: to confirm |
| `tex/med-a.jpg` | The day picture over the Mediterranean, sharpened with a land-cover map; snow added by height | Day picture as above. Land cover: `globecover20k.png` from github.com/DerMattinger/MinecraftEarthMap, itself made from ESA GlobCover. Height: `HeightMap20k.png` from the same repository, made from NASA Visible Earth topography | MinecraftEarthMap is MIT (© 2019 Mattias Brennecke). **GlobCover: © ESA 2010 and UCLouvain. Free for educational and scientific use with that credit; advertising or commercial use needs ESA's approval** (http://due.esrin.esa.int/page_globcover.php, read 30 November 2026) |
| `tex/med-b.jpg` | Red: distance to the coast at 60 pixels per degree. Green, blue: relief shading | Natural Earth as above; `HeightMap20k.png` as above | Public domain; MIT package, NASA data |
| `geo.json` | Country outlines at 1:50 million, world borders at 1:110 million | Natural Earth, through world-atlas 2.0.2 | Public domain; ISC |
| `match.json` | The engine's replay export of 28 November 2026 | This project (`engine/scripts/demo_match.py`) | The project's own |

Two things the owner should know:

1. **GlobCover limits commercial use.** One picture here (`tex/med-a.jpg`) depends on it. If the game earns money, that picture needs ESA's approval or another source for land cover.
2. **The NASA pictures come through other people's packages.** NASA material is generally free to use with credit, but neither package states the terms. Before a public release, take the pictures from NASA directly and record NASA's own terms.
