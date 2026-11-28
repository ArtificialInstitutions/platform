"""The performance budget from the engine spec, measured on stand-in modules of realistic size."""
import time

import numpy as np

from world_engine import BASE_SCHEMA, Engine, Field, Level, Module, Slot, World

GROUP_FIELDS = [Field(f"g{i}", Level.GROUP, "test", "stand-in group field") for i in range(6)]
COUNTRY_FIELDS = [Field(f"c{s.value}", Level.COUNTRY, "test", "stand-in country field") for s in Slot]
SCHEMA = BASE_SCHEMA.extended(GROUP_FIELDS + COUNTRY_FIELDS)


def make_module(slot: Slot) -> Module:
    out = f"c{slot.value}"
    group_out = GROUP_FIELDS[slot.value % 6].name if slot.value <= 6 else None

    class Busy(Module):
        name = f"busy_{slot.name.lower()}"
        reads = frozenset({"population", "gdp_pc", "land_border"})
        writes = frozenset({out} | ({group_out} if group_out else set()))
        event_types = frozenset({"effect"})

        def step(self, ctx):
            pop, gdp = ctx.state["population"], ctx.state["gdp_pc"]
            neighbours = ctx.state["land_border"] @ gdp.astype(np.float32)
            ctx.state[out] = np.log1p(gdp) * 0.01 + neighbours * 1e-6 + ctx.rng.normal(0, 0.01, pop.shape)
            if group_out:
                g = ctx.state[group_out]
                ctx.state[group_out] = np.tanh(g + ctx.rng.normal(0, 0.1, g.shape))
            ctx.emit("effect", country=ctx.state.countries[int(np.argmax(ctx.state[out]))])

    Busy.slot = slot
    return Busy()


def test_performance_budget(starting):
    from world_engine.data import load_starting_state
    state, _ = load_starting_state(schema=SCHEMA)
    engine = Engine([make_module(s) for s in Slot], schema=SCHEMA)
    world = World(engine, state, engine.library("perf"), seed=1)
    world.step()  # warm up
    t0 = time.perf_counter()
    world.run(99)
    per_world = (time.perf_counter() - t0) * 100 / 99
    per_year = per_world / 100
    assert per_year < 0.020, f"one year took {per_year * 1000:.1f} ms (budget 20 ms)"
    assert per_world < 3.0, f"one 100-year world took {per_world:.2f} s (budget 3 s)"
