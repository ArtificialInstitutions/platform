"""The engine: an ordered set of modules that advances a world one year at a time."""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path
from typing import Iterable

from .events import EVENT_TYPES
from .module import ContractError, Module, Slot, StateView, StepContext
from .params import Parameter, ParameterLibrary
from .rng import stream
from .schema import BASE_SCHEMA, Schema

ENGINE_VERSION = "0.1.0"


@lru_cache(maxsize=1)
def code_fingerprint() -> str:
    """A fingerprint of every line of the engine's own code. A rule or a number written in a module changes it,
    so two engines that would run a world differently never carry one name (found on 2 December 2026: the same
    decisions gave -1.20 and -0.28 under one name)."""
    root, h = Path(__file__).resolve().parent, hashlib.sha256()
    for file in sorted(root.rglob("*.py")):
        if "__pycache__" in file.parts:
            continue
        h.update(file.relative_to(root).as_posix().encode() + b"\0")
        h.update(file.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:12]


def source_commit() -> str | None:
    """The commit of the checkout the engine runs from, when it runs from one. Read from the files of the
    repository; nothing is run."""
    for folder in Path(__file__).resolve().parents:
        git = folder / ".git"
        if git.is_dir():
            try:
                head = (git / "HEAD").read_text().strip()
                if not head.startswith("ref:"):
                    return head[:40]
                ref = head.split(None, 1)[1]
                if (git / ref).exists():
                    return (git / ref).read_text().strip()[:40]
                for line in (git / "packed-refs").read_text().splitlines():
                    if line.endswith(" " + ref):
                        return line.split()[0][:40]
            except OSError:
                return None
            return None
    return None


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
        """Engine version, the exact modules and variants in use, and a fingerprint of the engine's code."""
        mods = ",".join(f"{m.name}:{m.variant}" for m in self.modules)
        return f"{ENGINE_VERSION}[{mods}]@{code_fingerprint()}"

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
