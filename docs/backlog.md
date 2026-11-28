# Backlog

Grouped by phase. Workstream numbers refer to the build plan: 1 engine, 2 evidence and policy language, 3 data, 4 AI client and turn protocol, 5 game server, 6 broadcast and screens, 7 research and data governance, 8 community and operations.

## Phase 0: foundations (current)

Goal: every part has a spec, and the tools and data are ready.

- [x] Create the repository, decision log and backlog.
- [ ] Settle the open questions in the decision log. (owner)
- [x] Engine architecture spec: approved 2026-11-28. (1)
- [x] Engine core from the approved spec: world state, module contract, yearly runner, random streams, parameter library, event log, snapshots, persistence, tests. (1)
- [ ] Policy language, version 0: 37 building blocks, interpreter, new ideas. Built on `engine/science-v0`; spec `docs/specs/policy-language.md` awaits approval. (2)
- [ ] Evidence-registry template, filled for 5 blocks as a trial. Every block effect already cites a source; entries marked "general knowledge, to verify" need checking against the source. (2)
- [ ] Science modules, version 0: all eleven modules, 195 countries, a century in about two seconds. Built on `engine/science-v0`; spec `docs/specs/science-modules-v0.md` awaits approval. (1)
- [ ] Owner decisions raised by the science modules: long-run low fertility (centre 1.45 or the UN's 1.75), the range of frontier growth. (owner)
- [ ] Turn protocol spec: briefing format, answer format, deadlines, structured output, the diary. (4)
- [x] Choose the pilot region: all 22 countries on the Mediterranean coast. (owner)
- [x] Starting state for the 22 pilot countries, country level: see `docs/data/mediterranean-coverage.md`. (3)
- [ ] Starting state at group level: age structure (UN WPP), urbanisation, identity groups. (3)
- [ ] Ethnic Power Relations data for the 22 pilot countries. (3)
- [x] Script that downloads the raw data, so the dataset can be rebuilt from scratch: `science/fetch_raw.sh`, then `build_panel.py`, `build_start.py`, `estimate/run_all.py`. (3)
- [ ] Data the shell cannot reach, to download by hand: UN WPP age data, UCDP after 2006, IMF public debt, Ethnic Power Relations, FaIR calibration. (3, owner)
- [ ] Install a local model on the owner's Mac (Ollama or LM Studio) and play one briefing-to-turn round by hand. (4, owner)
- [ ] Clickable mockup of the live match screen, to test the watching experience early. Design direction "Portolan" drafted as a Design canvas (desktop, phone, the AI's briefing); awaits the owner's view. (6)
- [ ] Gate review: the owner approves the specs. Then phase 1 starts.

## Phase 1: vertical slice

Goal: a full 100-year match in the Mediterranean plays end to end, and you can follow it.

- The Mediterranean: 22 countries governed by AIs on the owner's Mac, 30 building blocks. About 20 minutes per term with one local model, so a full test match runs overnight.
- Reuse the prototype's data pipeline, map and live-run generator; replace its rules.
- Moment cards, chains and the director, in a first rough form.

## Phase 2: deep engine

Goal: the engine passes the hindcast and the plural success test.

- All 12 modules, 195 countries, about 150 building blocks, engine variants.
- Evidence registry complete for every block; advisory panel across schools of thought.
- Hot spots move to compiled code only if the performance budget is missed.

## Phase 3: multiplayer game

Goal: a playtest with 6 to 8 friends who want to play again.

- Constitution workshop, broadcast screen, newspaper, online region matches.

## Phase 4: open beta

Goal: 100 players and a clean first research dataset.

- Leagues, verified runs, moderation, research archive, open dataset, consent flow.

## Phase 5: persistent world

Built alongside from phase 1; opens after the beta.

## Not now

- Shocks module: pandemics, financial crises, droughts, breakthroughs (after phase 1).
- Entrenchment: long-held institutional reforms becoming part of a country's anchor.
- Country-specific climate damages (Burke, Hsiang and Miguel 2015) instead of one global curve.

- Other worlds: a shared lake, a city, a climate summit, a market, an education system.
- History mode starting in 1990 as a playable mode (the 1990 to 2025 hindcast comes first, in phase 2).
- Crisis challenges and steelman weeks.
- Prediction game for players and spectators.
- Mobile app.
