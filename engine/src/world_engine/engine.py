"""The engine: an ordered set of modules that advances a world one year at a time."""
from __future__ import annotations

from typing import Iterable

from .events import EVENT_TYPES
from .module import ContractError, Module, Slot, StateView, StepContext
from .params import Parameter, ParameterLibrary
from .rng import stream
from .schema import BASE_SCHEMA, Schema

ENGINE_VERSION = "0.1.0"


class Engine:
    def __init__(self, modules: Iterable[Module] = (), schema: Schema = BASE_SCHEMA, strict: bool = False):
        """strict=True also verifies, after every step, that no undeclared field changed (slower; for tests)."""
        self.schema = schema
        self.strict = strict
        mods = list(modules)
        self._check(mods)
        self.modules: tuple[Module, ...] = tuple(m for _, m in sorted(enumerate(mods), key=lambda im: (im[1].slot, im[0])))

    def _check(self, mods: list[Module]) -> None:
        names, writers = set(), {}
        for m in mods:
            if not m.name or m.name in names:
                raise ContractError(f"module name missing or used twice: '{m.name}'")
            names.add(m.name)
            if not isinstance(getattr(m, "slot", None), Slot):
                raise ContractError(f"module '{m.name}' has no slot")
            for f in (*m.reads, *m.writes):
                if f not in self.schema:
                    raise ContractError(f"module '{m.name}' declares unknown field '{f}'")
            for f in m.writes:
                if f in writers:
                    raise ContractError(f"'{f}' is written by both '{writers[f]}' and '{m.name}'; every field has one writer")
                writers[f] = m.name
            for p in m.parameters:
                if not p.name.startswith(m.name + "."):
                    raise ContractError(f"parameter '{p.name}' must be named '{m.name}.<name>'")
            unknown = set(m.event_types) - EVENT_TYPES
            if unknown:
                raise ContractError(f"module '{m.name}' declares unknown event types {sorted(unknown)}")

    @property
    def signature(self) -> str:
        """Engine version plus the exact modules and variants in use."""
        mods = ",".join(f"{m.name}:{m.variant}" for m in self.modules)
        return f"{ENGINE_VERSION}[{mods}]"

    def parameters(self) -> list[Parameter]:
        return [p for m in self.modules for p in m.parameters]

    def library(self, version: str) -> ParameterLibrary:
        return ParameterLibrary(version, self.parameters())

    def step_year(self, world) -> None:
        year = world.year
        inputs = world._record_inputs(year)
        for m in self.modules:
            guard = self._fingerprints(world.state, m) if self.strict else None
            ctx = StepContext(
                year=year,
                state=StateView(world.state, m),
                params={n: world.params[n] for n in m.parameter_names},
                rng=stream(world.seed, f"module:{m.name}", year),
                inputs=inputs if m.slot is Slot.POLICIES else {},
                seed=world.seed,
                _log=world.log,
                _module=m,
            )
            m.step(ctx)
            if guard is not None and guard != self._fingerprints(world.state, m):
                raise ContractError(f"module '{m.name}' changed a field it does not write")

    @staticmethod
    def _fingerprints(state, m: Module) -> dict[str, bytes]:
        return {n: a.tobytes() for n, a in state.arrays.items() if n not in m.writes}
