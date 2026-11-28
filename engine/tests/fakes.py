"""Stand-in modules for testing the engine machinery. They are not science."""
import numpy as np

from world_engine import Grade, Module, Parameter, Slot


def param(name, low, central, high):
    return Parameter(name, "test unit", low, central, high, Grade.DESIGN, "test stand-in")


class Grow(Module):
    name, slot = "grow", Slot.ECONOMY
    reads = frozenset({"population"})
    writes = frozenset({"gdp_pc"})
    parameters = (param("grow.rate", 0.0, 0.02, 0.04),)
    event_types = frozenset({"effect"})

    def step(self, ctx):
        gdp = ctx.state["gdp_pc"]
        noise = ctx.rng.normal(0.0, 0.01, gdp.shape)
        ctx.state["gdp_pc"] = gdp * (1 + ctx.params["grow.rate"] + noise)
        i = int(np.argmax(noise))
        ctx.emit("effect", country=ctx.state.countries[i], magnitude=float(noise[i]))


class Shocks(Module):
    name, slot = "shocks", Slot.SHOCKS
    writes = frozenset({"homicide_rate"})
    parameters = (param("shocks.size", 0.1, 0.2, 0.3),)
    event_types = frozenset({"shock"})

    def step(self, ctx):
        hit = ctx.rng.random(len(ctx.state.countries)) < 0.05
        ctx.state["homicide_rate"] = ctx.state["homicide_rate"] * np.where(hit, 1 + ctx.params["shocks.size"], 1.0)
        for i in np.flatnonzero(hit):
            ctx.emit("shock", country=ctx.state.countries[i])


class Policy(Module):
    """Applies a turn's 'military_spending' value and links the change to the decision."""
    name, slot = "policy", Slot.POLICIES
    writes = frozenset({"military_spending"})
    event_types = frozenset({"policy_change"})

    def step(self, ctx):
        for country, turn in ctx.inputs.items():
            if "military_spending" in turn.payload:
                i = ctx.state.index[country]
                ctx.state["military_spending"][i] = turn.payload["military_spending"]
                ctx.emit("policy_change", country=country, magnitude=turn.payload["military_spending"],
                         causes=[turn.event_id])


class ReadsUndeclared(Module):
    name, slot = "reads_undeclared", Slot.HEALTH
    writes = frozenset({"life_expectancy"})

    def step(self, ctx):
        ctx.state["gini"]


class WritesUndeclared(Module):
    name, slot = "writes_undeclared", Slot.HEALTH
    reads = frozenset({"gini"})

    def step(self, ctx):
        ctx.state["gini"] = 0.0


class WritesReadOnly(Module):
    name, slot = "writes_read_only", Slot.HEALTH
    reads = frozenset({"gini"})

    def step(self, ctx):
        ctx.state["gini"][0] = 0.0


class Sneaky(Module):
    """Keeps a reference to the raw state and changes a field behind the contract's back."""
    name, slot = "sneaky", Slot.HEALTH

    def __init__(self, state):
        self.raw = state

    def step(self, ctx):
        self.raw.arrays["gini"][0] += 1.0


class EmitsUndeclared(Module):
    name, slot = "emits_undeclared", Slot.HEALTH

    def step(self, ctx):
        ctx.emit("treaty")
