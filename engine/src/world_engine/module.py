"""The module contract.

Every module, and every variant of a module, declares what it reads, what it
writes, its parameters and the events it reports. The engine enforces the
declaration: a module that touches an undeclared field fails loudly.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any, Mapping

import numpy as np

from .events import EventLog
from .params import Parameter


class Slot(IntEnum):
    """The 17 steps of a simulated year, in the order they run."""
    POLICIES = 1
    SHOCKS = 2
    DEMOGRAPHY = 3
    EDUCATION_LABOUR = 4
    ECONOMY = 5
    TRADE_PRICES = 6
    PUBLIC_FINANCE = 7
    DISTRIBUTION = 8
    HEALTH = 9
    ENERGY_EMISSIONS = 10
    CLIMATE = 11
    INSTITUTIONS = 12
    PUBLIC_OPINION = 13
    CONFLICT = 14
    MIGRATION = 15
    DIPLOMACY = 16
    RECORD = 17


class ContractError(RuntimeError):
    pass


class Module:
    """Base class. Subclasses set the class attributes and implement step()."""

    name: str = ""
    slot: Slot
    variant: str = "default"
    reads: frozenset[str] = frozenset()
    writes: frozenset[str] = frozenset()
    parameters: tuple[Parameter, ...] = ()
    event_types: frozenset[str] = frozenset()

    def step(self, ctx: "StepContext") -> None:
        raise NotImplementedError

    @property
    def parameter_names(self) -> tuple[str, ...]:
        return tuple(p.name for p in self.parameters)


class StateView:
    """What a module sees of the world: only its declared fields."""

    def __init__(self, state, module: Module):
        self._state = state
        self._module = module

    @property
    def countries(self) -> tuple[str, ...]:
        return self._state.countries

    @property
    def index(self) -> Mapping[str, int]:
        return self._state.index

    @property
    def groups(self):
        return self._state.groups

    def __getitem__(self, name: str) -> np.ndarray:
        m = self._module
        if name in m.writes:
            return self._state.arrays[name]
        if name in m.reads:
            view = self._state.arrays[name].view()
            view.setflags(write=False)
            return view
        raise ContractError(f"module '{m.name}' reads '{name}' without declaring it")

    def __setitem__(self, name: str, value) -> None:
        if name not in self._module.writes:
            raise ContractError(f"module '{self._module.name}' writes '{name}' without declaring it")
        self._state.arrays[name][...] = value


@dataclass
class TurnInput:
    event_id: int
    payload: Any


@dataclass
class StepContext:
    year: int
    state: StateView
    params: Mapping[str, float]
    rng: np.random.Generator
    inputs: Mapping[str, TurnInput]
    seed: int
    _log: EventLog
    _module: Module

    def emit(self, type: str, country: str | None = None, magnitude: float | None = None,
             data: dict | None = None, causes=()) -> int:
        if type not in self._module.event_types:
            raise ContractError(f"module '{self._module.name}' emits '{type}' without declaring it")
        return self._log.emit(year=self.year, type=type, module=self._module.name, country=country,
                              magnitude=magnitude, data=data, causes=causes)
