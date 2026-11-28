# World engine

The engine core from the [architecture spec](../docs/specs/engine-architecture.md): world state, module contract, yearly runner, random streams, parameter library, event log, snapshots, replay and persistence. It contains no science yet; each module arrives with its own approved spec.

## Run the tests

```bash
cd engine
python3 -m pip install -e ".[test]"
python3 -m pytest
```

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

## Adding a module

1. Its spec is approved and its fields are added to `BASE_FIELDS` in `schema.py`.
2. Subclass `Module`: set `name`, `slot`, `reads`, `writes`, `parameters` (named `module.parameter`, each with range, grade and evidence) and `event_types`.
3. Implement `step(ctx)`: read and write through `ctx.state`, draw chance from `ctx.rng`, report through `ctx.emit(...)`, naming causes.
4. Add tests against the real data the spec names.

The engine refuses a module that reads, writes or reports anything it hasn't declared, and refuses two modules writing the same field.

## Guarantees the tests check

- The same seed, modules, parameters and turns always give the same world.
- Adding a module never changes another module's random draws or parameter values.
- Replaying from any term's snapshot reproduces the original exactly, events included.
- A saved world continues exactly after loading, and refuses an engine or parameter library it wasn't made with.
- One simulated year for 195 countries stays under 20 ms, and a 100-year world under 3 s.
