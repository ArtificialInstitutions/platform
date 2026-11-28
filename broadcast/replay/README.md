# Match replay (prototype)

An animated replay of one match on the sea chart of the "Portolan" direction (decision 29), with the running log and the
newspaper of each term. Published for the owner as a Claude artifact; this folder holds its source.

- `index.html`: the page. It is written for the artifact viewer, which wraps it in a document; to open it locally, wrap it the same way and serve the folder.
- `geo.json`: coastlines and country outlines of the Mediterranean, projected, from Natural Earth (see `docs/data/sources.md`).
- `replay.json`: not committed. Make it with `python3 engine/scripts/demo_match.py 2026 broadcast/replay/replay.json` (about one minute).

The match in the replay is a demonstration: eight governments are scripted rules, not AIs. The page says so at the top.
The newspaper's text comes from `engine/src/world_engine/newspaper.py`; the page only lays it out.
