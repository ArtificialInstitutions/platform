# World engine

The engine core from the [architecture spec](../docs/specs/engine-architecture.md) (world state, module contract, yearly runner, random streams, parameter library, event log, snapshots, replay and persistence), plus the [policy language](../docs/specs/policy-language.md) and the [science modules](../docs/specs/science-modules-v0.md), both approved: a full world of 195 countries that runs a century in about three seconds. Where every number comes from: [data sources](../docs/data/sources.md) and [literature](../docs/data/literature.md).

```python
from world_engine.build import build_world

world = build_world(seed=7)                    # this world's own draw of every uncertain parameter
world.submit("EGY", {"policies": [{"block": "health", "setting": 2}],
                     "ideas": [{"text": "Every governorate runs a water council chosen by lot"}]})
world.run(100)
world.log.of_type("indicator")[-1].data       # world totals in 2125
```

## Run the tests

```bash
cd engine
python3 -m pip install -e ".[test]"
python3 -m pytest
```

## Run an ensemble and a policy experiment

```bash
python3 scripts/ensemble_report.py 48        # writes docs/reports/ensemble-v0.md, including the comparison with UN WPP 2024
python3 scripts/demo_match.py 2026 replay.json  # a century with scripted governments: the replay and its newspaper
python3 scripts/usual_course.py 40 ../docs/reports/usual-course-2026-11.md  # governments against the usual course, and luck
```

## Play a match

```bash
python3 scripts/play_match.py                # the game's rules with eight scripted governments: match.json and sheet.md
python3 scripts/play_match.py ITA italy.txt --model <name>  # your own AI governs Italy; see ../client/README.md
```

The rules are in the [game-loop spec](../docs/specs/game-loop.md); what an AI is shown is in the [turn protocol](../docs/specs/turn-protocol.md).

## Write the data coverage report

```bash
python3 scripts/coverage_report.py mediterranean
```

## Layout

| File | What it does |
| --- | --- |
| `schema.py` | Every field the world can hold, with level, unit and meaning |
| `groups.py` | Population groups: income, age, place and identity, per country |
| `state.py` | The world state as NumPy arrays, with fingerprints and compression |
| `rng.py` | Named random streams from seed, name and year |
| `params.py` | Parameters with ranges, grades and evidence; the versioned library |
| `events.py` | The event log, with causes |
| `module.py` | The module contract and the 17 slots of a simulated year |
| `engine.py` | Checks the contracts and runs the modules in order |
| `world.py` | One simulated future: turns, terms, snapshots, replay, save and load |
| `data.py` | The starting state from the prototype's sourced dataset |
| `regions.py` | Named groups of countries, such as the Mediterranean |
| `science.py` | Reads the parameter library written by `science/estimate/run_all.py` |
| `library/` | `science-0.2.json` (estimated parameters, joint draws, tables) and `start-2025.json` (extra starting values and 1950-2025 history) |
| `policy/` | The policy language: `blocks-0.1.toml` (the building blocks, as data), the catalogue and channels, the interpreter, new ideas, the policy module |
| `modules/` | The science modules: demography (cohort model), education, economy, public finance, distribution, energy, climate, institutions, wellbeing, conflict, record |
| `build.py` | Assembles the full engine and the 2025 world |
| `ensemble.py` | Many worlds: Latin hypercube draws, twin-world experiments, sensitivity |

## Adding a module

1. Its spec is approved and its fields are added to `BASE_FIELDS` in `schema.py` (science fields: `modules/fields.py`).
2. Subclass `Module`: set `name`, `slot`, `reads`, `writes`, `parameters` (named `module.parameter`, each with range, grade and evidence) and `event_types`.
3. Implement `step(ctx)`: read and write through `ctx.state`, draw chance from `ctx.rng`, report through `ctx.emit(...)`, naming causes.
4. Add tests against the real data the spec names.

The engine refuses a module that reads, writes or reports anything it hasn't declared, and refuses two modules writing the same field.

## Adding a policy

Add a `[[block]]` to `policy/blocks-0.1.toml`: setting, fiscal rule, and effects on existing channels, each with low, central and high sizes, a grade and evidence. No code. The tests refuse a block whose effects all point one way unless it says where the other side comes from.

## Guarantees the tests check

- The same seed, modules, parameters and turns always give the same world.
- Adding a module never changes another module's random draws or parameter values.
- Replaying from any term's snapshot reproduces the original exactly, events included.
- A saved world continues exactly after loading, and refuses an engine or parameter library it wasn't made with.
- One simulated year for 195 countries stays under 20 ms, and a 100-year world under 3 s (machinery only; the full world takes about 3 s per century).
- Every channel has a reader; no module but the policy module sees turns; the briefing an AI sees holds no effect sizes.
- Twin worlds with the same luck show each tested policy pushing the way its evidence says.
