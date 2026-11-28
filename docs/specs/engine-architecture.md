# Engine architecture

Status: approved · Date: 2026-11-28 · Workstream: 1

Reviewed as a Claude Doc ([Engine Architecture Spec](https://claude.ai/artifact/2ws7c1SKQ3TeL8YDC26Mk1)); this file is the approved version.

## Summary

The engine stands on proven open science rather than reinventing it, and adds what no existing engine has: AI decision makers, a policy language open to every school, and validation before every season. Six decisions shape it:

1. **Science offline, emulators online.** Heavy scientific models (climate, demography, trade, agent-based economics) run offline to calibrate the engine and to train fast stand-ins called emulators. The game runs the emulators, so a whole century takes seconds while staying faithful to the science.
2. **Reuse open engines where they are best in class.** FaIR for climate, Wittgenstein Centre projections for population and education, a gravity model estimated with the USITC's open tools for trade, BeforeIT.jl for deep economics, Concordia for free-text ideas.
3. **Population groups as the unit of society.** Each country holds groups by income, age, place and identity, linked by trade, treaties and alliances.
4. **A fixed yearly step.** Modules run in a fixed order each simulated year; feedback loops close with a one-year lag, as in established world models.
5. **One interface, swappable modules, one event log.** Any module can be deepened or replaced by a rival theory. Every decision, cause and effect is recorded, so any match can be replayed exactly.
6. **Python.** The open scientific tools we reuse are Python, replays only need the event log, and researchers can read Python. This replaces the build plan's earlier choice of Rust.

## What we reuse

| Engine or dataset | Licence | What it does | How we use it |
| --- | --- | --- | --- |
| [FaIR](https://github.com/OMS-NetZero/FAIR), simple climate model | Apache-2.0 | Global temperature from emissions; calibrated probabilistic ensembles consistent with the IPCC's 2021 assessment | Runs the climate each simulated year; each match draws one ensemble member |
| [Wittgenstein Centre 2023 projections](https://iiasa.ac.at/models-tools-data/ssp-2023) (IIASA) | Open access | Population by age, sex and six education levels for 200 countries, 2020 to 2100, in seven scenarios | Baseline futures, calibration targets and the range of plausible demographic futures |
| UN World Population Prospects 2024 | Open | Births, deaths and migration by age | Starting rates for the demography module |
| [BeforeIT.jl](https://arxiv.org/abs/2502.13267v1) (Bank of Italy) | Apache-2.0 | The agent-based macro model of Poledna et al., orders of magnitude faster than the original | Offline, simulates policy shocks to train the economy emulator's short-run responses; a deep economy variant for countries with detailed national accounts |
| [USITC Gravity Modeling Environment](https://www.usitc.gov/data/gravity/gme.htm) and its trade datasets | Open source | Gravity models of trade by industry | Estimates how tariffs, trade agreements, sanctions and distance shape trade between countries |
| [VIEWS](https://github.com/prio-data/views_pipeline) (Uppsala, PRIO) | CC BY-NC-SA 4.0, non-commercial | Conflict forecasting models and their evaluation | Method reference only: we train our own conflict-risk model on open UCDP and V-Dem data |
| [OpenFisca](https://interoperable-europe.ec.europa.eu/collection/joinup/solution/openfisca) | AGPL | Laws written as code that computes taxes and benefits | Pattern for the policy language; not a dependency |
| [Concordia](https://github.com/google-deepmind/concordia) (Google DeepMind) | Apache-2.0 | Generative agents and a Game Master that resolves free-text actions | The translation panel for new ideas, and samples of simulated citizens |
| [International Futures](https://en.wikipedia.org/wiki/International_Futures) | Free to use | Linked sub-models of 183 countries | Its documented equations as a reference, its outputs as a cross-check |

The prototype's data (V-Dem, World Bank, UN, UCDP, World Happiness Report, Our World in Data, SIPRI) becomes the starting state.

## Science offline, emulators online

```
Offline, between seasons (science layer)
  Open data  ->  Existing models  ->  Calibration  ->  Parameter library
  1990-2025      FaIR, Wittgenstein,   fit to history,   ranges, variants,
                 BeforeIT, gravity     train emulators   emulators; versioned
                                                               |
                                                               | drawn per match
Online, every match (game engine)                              v
  AI turns  ->  Interpreter  ->  Yearly step (all countries)  ->  Event log
```

Between seasons, the heavy models run against real data and produce a versioned parameter library. During a match, the game engine only reads that library. Match results never feed back into calibration: only real-world data does.

## World state

| Level | What it holds | Size |
| --- | --- | --- |
| Global | Temperature, greenhouse-gas stocks, world prices of energy and food, the technology frontier | One record |
| Country | Economy by sector, public finances, institutions and freedoms, energy mix and emissions, military, conflict state, active policies | 195 records |
| Population group | People, income, education, health, jobs, mood and trust | About 30 per country |
| Link between two countries | Trade, treaties, alliances, sanctions, migration, trust | 195 × 195, mostly empty |
| International institution | Members, rules, budget and purpose of the organisations AIs create | Grows during play |

Population groups combine 5 income groups, 3 age bands (under 15, working age, 65 and over) and 2 places (cities, countryside), further split by politically relevant identity groups from the Ethnic Power Relations dataset, each with its access to power. Every field carries its unit, its source and whether it was estimated.

## The yearly step

Modules run in a fixed order that follows cause and effect. Effects that point backwards in the list arrive the following year.

1. Policies (interpreter, phased in by state capacity)
2. Shocks (drawn at historical rates)
3. Demography
4. Education and labour
5. Economy
6. Trade and prices
7. Public finance
8. Distribution
9. Health
10. Energy and emissions
11. Climate (FaIR) and damages
12. Institutions
13. Public opinion
14. Conflict, including wars AIs choose
15. Migration
16. Diplomacy
17. Record: indicators and events to the event log

## Module contract

| Part | What it declares | Why |
| --- | --- | --- |
| Reads | The state fields it uses | No hidden coupling |
| Writes | The state fields it changes | Two modules never fight over a field |
| Parameters | Every number with unit, range, evidence entry and grade | Neutrality; link to the evidence registry |
| Step | How it advances one year from the state, its parameters and its own random stream | Same inputs, same result |
| Events | What it reports to the event log | Broadcast, newspaper, research |
| Tests | Real data it must reproduce, and pass criteria | Validation before every season |

**Variants.** Contested science gets several variants of a module. A match draws one per contested module without telling players; research ensembles run them all.

**Emulators.** A module whose step is a fast model trained on a heavy one. It declares its source model, training range and measured accuracy; outside its range it widens its uncertainty and logs a warning.

## Interpreter, uncertainty and randomness

The interpreter reads a turn in building blocks, checks each block (valid, within budget and red lines, physically possible), translates it into instrument settings, and phases them in by state capacity with leakage rising with corruption. Ideas the blocks can't express go to a translation panel of models from different companies; disagreement widens the effect range; every such idea is filed in the idea registry.

| Kind of uncertainty | Example | Handling |
| --- | --- | --- |
| Parameters | How much a tax rise slows growth | Drawn per match from evidence ranges; sampled systematically in research ensembles |
| Structure | Supply-driven or demand-driven growth | Engine variants |
| Luck | When a pandemic strikes | Seeded random streams |

Each world has one seed, split into named streams (parameter draws, shocks, each module, default governments), so changing one module never shifts another's luck. Same seed, engine version, parameter library and decisions give an identical world *on the same platform*. *(Revised 2026-11-28.)* Measured in review: the same run with the processor's AVX-512 instructions switched off ends in a different checksum, because NumPy computes exponentials and logarithms with different instructions on different processors and the last digits differ. A world therefore records the platform it was made on (Python, NumPy, processor features) and a fingerprint of the state at the start of every term; `World.verify()` replays each term and names the first one that does not reproduce, and loading a world on another platform warns. The version of the parameter library now carries a fingerprint of the library and catalogue files, so a file regenerated under the same name is refused. Official matches and their replays run in one pinned environment (backlog).

## Event log, replay and long-running worlds

Each event records year, country, type, size and the events that caused it. Modules supply direct causal links; turning-point reruns (the same world without a decision, under the same luck) supply attribution for diffuse effects. The full state is saved at the start of every term; any year can be replayed from the nearest snapshot plus the log.

A world is a stored object: seed, engine version, parameter-library version, constitutions, snapshots, log and turn windows (2 minutes live, 6 hours persistent). At a deadline the server runs an absent player's constitution on a standard open model. A world keeps its versions for life; finished worlds move to the research archive.

## Language and performance budget

Python with NumPy, calculating all countries at once. Hot spots move to compiled code (Numba, or Rust through PyO3) only if a target is missed.

| Task | Target |
| --- | --- |
| One simulated year, all 195 countries | Under 20 ms |
| One 100-year world | Under 3 s |
| Turning points after a match, about 100 reruns in parallel | Under 2 min |
| A research ensemble of 1,000 worlds on one server | Under 1 hour |
| The engine's share of a live match | Under 1% of match time |

## Tests

- **Contract:** each module touches only the fields it declares.
- **Blocks:** each building block reproduces the effect size in its evidence entry.
- **Modules:** each module against its own history, 1990 to 2025.
- **World:** hindcast, neutrality tests, emulator accuracy, determinism.

All run on every pull request through GitHub Actions.

## Phase 1 scope

All 195 countries are simulated, and all 22 countries on the Mediterranean coast are governed by AIs. Every module gets a simple first version (see the Claude Doc for the module table); each module's science gets its own spec before implementation.

## Decisions (2026-11-28)

| Question | Decision |
| --- | --- |
| Language | Python, with compiled code only for hot spots |
| Licence | The code stays private for now; the licence is chosen when it opens |
| Pilot region | All 22 countries on the Mediterranean coast, all governed by AIs |
| Identity groups | Included from the first version, from the Ethnic Power Relations dataset |
| Approval | Approved; implementation of the engine core has started |
