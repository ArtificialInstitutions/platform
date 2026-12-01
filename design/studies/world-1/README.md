# The world, first studies

Fifteen still pictures for the owner to judge before anything is rebuilt (decision 101): the world from orbit down to one country, and four events in three frames each. Drawn on 30 November 2026 by the design session. They are studies, not screens of the game: nothing here reads a match record, and every year, government and event in them is an invented example.

The same stills are on a design canvas in Claude, with the interface of the design system on top: https://claude.ai/artifact/WqCYumTbYAczfCAwFtZFsZ (private to the owner).

## What they show

| File | What |
| --- | --- |
| `stills/orbit.jpg` | The Earth from orbit in dark space, with no glow (#101), lit from the west. The hall |
| `stills/region.jpg` | The Mediterranean at a slant from high orbit: the curve of the Earth, then the country plates and the seams between them |
| `stills/italy-seal.jpg` | Italy at country level; a decision: the round seal, the emblem's broken ring in gold, hangs over the country and casts its shadow on it (#52, #100) |
| `stills/war-*.jpg` | War crosses a border: columns gather on one side, cross and burn the towns, then people leave behind the front. Syria and Türkiye |
| `stills/protest-*.jpg` | A protest gathers and swells: a few people in a square, streams along the avenues, a full square at dusk. Cairo |
| `stills/poverty-*.jpg` | Poverty sinks and empties: a full town, then dry fields and empty houses in flat light, then people walking to the harbour and a ship leaving. Patras |
| `stills/prosperity-*.jpg` | Prosperity rises and lights up: a small port, then cranes and new frames, then new districts and towers lit at dusk. Tangier |

Each event has its own direction of movement and its own light, as the working assumptions in `design/design-brief.md` ask. The light turns in each crisis (#49).

## How they were made

- The land is drawn by rule, not from photographs: heights, a coarse land cover, latitude, slope and distance to the coast decide its colour; field parcels, orchards, forest and snow are drawn as detail. Borders are seams: a narrow cut between country plates, as in the design system.
- One Earth for every picture: a sphere with a world texture, and detailed patches of land laid over it. The camera only comes closer (#50).
- Rendered with Blender 5.3 (Cycles) in the design session's workspace. Figures, vehicles, buildings, ships and smoke are built in code; there are no model files.
- Figures are shown at board scale: a tank is drawn about a hundred times its size, a person a few hundred times, so that they read at country level (#51 asks how realistic they should be; these stills are the first answer to judge).

`src/` holds the scripts as they ran. They are a record, not a build step: they read and write fixed paths on the design session's machine, and the data they read is not stored here (see the table below).

## Checked, and not

- Checked: every still was looked at by the design session; names of places and the drawing of borders, coasts, rivers and towns follow the sources below.
- Not checked: how any of it moves; a real laptop or phone; whether people who have not seen the brief understand an event from the picture alone. That is the question for the owner.
- Known limits: the Nile in Cairo reads as a pale band, not as water; the towns are built from repeated blocks; the people in the war's last frame read as lines more than as people; the middle frames of poverty and prosperity differ little from the first; the land cover has only a few classes, so forests and fields are partly drawn by rule.

## Sources and licences

No file brought in from outside is stored in this folder. The pictures are made from:

| Data | Source | Licence or terms |
| --- | --- | --- |
| Heights and depths | `HeightMap20k.png` from github.com/DerMattinger/MinecraftEarthMap, made from NASA Visible Earth topography and bathymetry | Package MIT; NASA material generally free with credit. **To confirm before anything is public**, as for the Italy model |
| A coarse land cover (desert, vegetation, sparse, forest, ice) | `globecover20k.png` from the same package, made from ESA GlobCover | ESA's terms limit commercial use. **To confirm before anything is public** |
| Countries | Natural Earth 1:10 million, through the npm package world-atlas 2.0.2 | Public domain; world-atlas ISC |
| Rivers, lakes, built-up areas, towns, roads | Natural Earth 1:10 million (`ne_10m_rivers_lake_centerlines`, `ne_10m_rivers_europe`, `ne_10m_lakes`, `ne_10m_lakes_europe`, `ne_10m_urban_areas`, `ne_10m_populated_places_simple`, `ne_10m_roads`) from github.com/nvkelso/natural-earth-vector | Public domain |

Blender is GPL; it is a tool and none of it is in the pictures' terms. The pictures and scripts are the project's own.
