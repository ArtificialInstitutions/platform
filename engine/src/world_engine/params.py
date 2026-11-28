"""Parameters with their evidence, and the versioned library they live in.

Every number in a module is a Parameter: a range drawn from research, a grade
and a link to its evidence entry. Each world draws one value per parameter
when it is created; research ensembles sample the ranges systematically.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Mapping

import numpy as np

from .rng import stream


class Grade(str, Enum):
    STRONG = "strong"
    MODERATE = "moderate"
    CONTESTED = "contested"
    DESIGN = "design choice"


@dataclass(frozen=True)
class Parameter:
    name: str          # "module.parameter"
    unit: str
    low: float
    central: float
    high: float
    grade: Grade
    evidence: str      # evidence-registry entry; for design choices, the reason
    description: str = ""
    distribution: str = "triangular"  # triangular | uniform | fixed

    def __post_init__(self):
        if "." not in self.name:
            raise ValueError(f"{self.name}: parameter names are 'module.name'")
        if not self.low <= self.central <= self.high:
            raise ValueError(f"{self.name}: needs low <= central <= high")
        if not self.evidence.strip():
            raise ValueError(f"{self.name}: every parameter needs evidence or, for design choices, a reason")
        if self.distribution not in ("triangular", "uniform", "fixed"):
            raise ValueError(f"{self.name}: unknown distribution {self.distribution}")

    def from_unit(self, u: float) -> float:
        """Map a number in [0, 1) to a value, through the inverse of the distribution."""
        lo, c, hi = self.low, self.central, self.high
        if self.distribution == "fixed" or lo == hi:
            return c
        if self.distribution == "uniform":
            return lo + u * (hi - lo)
        cut = (c - lo) / (hi - lo)
        if u < cut:
            return lo + np.sqrt(u * (hi - lo) * (c - lo))
        return hi - np.sqrt((1 - u) * (hi - lo) * (hi - c))


@dataclass(frozen=True)
class JointGroup:
    """Parameters estimated together, kept as rows of values drawn together.

    The coefficients of one equation are correlated: drawn one by one from their separate
    ranges, they combine into equations that never fitted the data. A world therefore picks
    one whole row (a bootstrap refit, or a draw from the estimate's sampling distribution).
    """
    name: str
    names: tuple[str, ...]
    rows: np.ndarray  # shape (draws, len(names))

    def __post_init__(self):
        if self.rows.ndim != 2 or self.rows.shape[1] != len(self.names) or len(self.rows) == 0:
            raise ValueError(f"joint group {self.name}: rows do not match its parameters")


class ParameterLibrary:
    """All parameters of one engine build, under one version name."""

    def __init__(self, version: str, parameters: Iterable[Parameter] = (), joint: Iterable[JointGroup] = ()):
        self.version = version
        self.parameters: dict[str, Parameter] = {}
        self.joint: dict[str, JointGroup] = {}
        for p in parameters:
            self.add(p)
        for g in joint:
            self.add_joint(g)

    def add_joint(self, g: JointGroup) -> None:
        missing = set(g.names) - set(self.parameters)
        if missing:
            raise ValueError(f"joint group {g.name} names unknown parameters {sorted(missing)}")
        taken = {n for other in self.joint.values() for n in other.names} & set(g.names)
        if taken:
            raise ValueError(f"parameters {sorted(taken)} are already in another joint group")
        self.joint[g.name] = g

    def _apply_joint(self, values: dict[str, float], pick) -> dict[str, float]:
        for name, g in sorted(self.joint.items()):
            row = g.rows[pick(name, len(g.rows))]
            values.update({n: float(v) for n, v in zip(g.names, row)})
        return values

    def add(self, p: Parameter) -> None:
        if p.name in self.parameters:
            raise ValueError(f"parameter defined twice: {p.name}")
        self.parameters[p.name] = p

    def central(self) -> dict[str, float]:
        return {n: p.central for n, p in self.parameters.items()}

    def draw(self, seed: int) -> dict[str, float]:
        """One value per parameter. Each parameter has its own random stream, so adding a
        parameter or a module never changes the values drawn for the others."""
        values = {n: float(p.from_unit(stream(seed, f"parameter:{n}").random()))
                  for n, p in sorted(self.parameters.items())}
        return self._apply_joint(values, lambda g, k: int(stream(seed, f"joint:{g}").integers(k)))

    def latin_hypercube(self, n: int, rng: np.random.Generator) -> list[dict[str, float]]:
        """n parameter sets that cover every parameter's range evenly."""
        names = sorted(self.parameters)
        cols = {}
        for name in names:
            u = (rng.permutation(n) + rng.random(n)) / n
            cols[name] = [float(self.parameters[name].from_unit(x)) for x in u]
        sets = [{name: cols[name][i] for name in names} for i in range(n)]
        for g_name, g in sorted(self.joint.items()):  # rows of joint groups are stratified the same way
            u = (rng.permutation(n) + rng.random(n)) / n
            order = np.argsort(g.rows[:, 0], kind="stable")  # rows sorted by their first parameter
            for i in range(n):
                row = g.rows[order[min(int(u[i] * len(g.rows)), len(g.rows) - 1)]]
                sets[i].update({k: float(v) for k, v in zip(g.names, row)})
        return sets

    def subset(self, names: Iterable[str], values: Mapping[str, float]) -> dict[str, float]:
        return {n: values[n] for n in names}
