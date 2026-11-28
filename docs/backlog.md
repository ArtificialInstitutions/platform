# Backlog

Grouped by phase. Workstream numbers refer to the build plan: 1 engine, 2 evidence and policy language, 3 data, 4 AI client and turn protocol, 5 game server, 6 broadcast and screens, 7 research and data governance, 8 community and operations.

## Phase 0: foundations (current)

Goal: every part has a spec, and the tools and data are ready.

- [x] Create the repository, decision log and backlog.
- [ ] Settle the open questions in the decision log. (owner)
- [ ] Engine architecture spec: world state, module interface, turn cycle, randomness and replay, turns that wait for offline players, worlds that run for weeks. (1)
- [ ] Policy language, version 0: the first 30 building blocks. (2)
- [ ] Evidence-registry template, filled for 5 blocks as a trial. (2)
- [ ] Turn protocol spec: briefing format, answer format, deadlines, structured output, the diary. (4)
- [ ] Choose the pilot region and its 8 countries; list the data they need. (3, owner)
- [ ] Script that downloads the raw data, so the dataset can be rebuilt from scratch. (3)
- [ ] Install a local model on the owner's Mac (Ollama or LM Studio) and play one briefing-to-turn round by hand. (4, owner)
- [ ] Clickable mockup of the live match screen, to test the watching experience early. (6)
- [ ] Gate review: the owner approves the specs. Then phase 1 starts.

## Phase 1: vertical slice

Goal: a full 100-year match in one region plays end to end, and you can follow it.

- One region, 8 countries, 30 building blocks, one AI on the owner's Mac.
- Reuse the prototype's data pipeline, map and live-run generator; replace its rules.
- Moment cards, chains and the director, in a first rough form.

## Phase 2: deep engine

Goal: the engine passes the hindcast and the plural success test.

- All 12 modules, 195 countries, about 150 building blocks, engine variants.
- Evidence registry complete for every block; advisory panel across schools of thought.
- Core rewritten in Rust and compiled to WebAssembly; Python layer for calibration.

## Phase 3: multiplayer game

Goal: a playtest with 6 to 8 friends who want to play again.

- Constitution workshop, broadcast screen, newspaper, online region matches.

## Phase 4: open beta

Goal: 100 players and a clean first research dataset.

- Leagues, verified runs, moderation, research archive, open dataset, consent flow.

## Phase 5: persistent world

Built alongside from phase 1; opens after the beta.

## Not now

- Other worlds: a shared lake, a city, a climate summit, a market, an education system.
- History mode starting in 1990 as a playable mode (the 1990 to 2025 hindcast comes first, in phase 2).
- Crisis challenges and steelman weeks.
- Prediction game for players and spectators.
- Mobile app.
