"""A world: one simulated future, from its seed to its event log.

A world can run for a 90-minute match or for weeks. It keeps the engine and
parameter versions it was created with, saves a snapshot at the start of every
term, and can be replayed exactly from any snapshot.
"""
from __future__ import annotations

import json
import platform
import sys
import warnings
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from .engine import Engine
from .events import EventLog
from .groups import GroupIndex
from .module import TurnInput
from .params import ParameterLibrary
from .state import WorldState

TERM_YEARS = 4
MAX_TURN_BYTES = 32_000  # a full turn (40 policies, 3 ideas, a statement) is about 6,000
MAX_TURN_DEPTH = 6       # {"policies": [{"block": ...}]} is 3 deep


class VersionMismatch(RuntimeError):
    pass


def _depth(x: Any, limit: int) -> int:
    """Nesting depth of plain data, counted without recursion and stopped just past the limit."""
    depth, level = 0, [x]
    while level and depth <= limit:
        level = [v for c in level if isinstance(c, (dict, list, tuple))
                 for v in (c.values() if isinstance(c, dict) else c)]
        depth += 1
    return depth


def platform_fingerprint() -> dict:
    """What decides the last digits of a floating-point result: the NumPy build and the processor features it
    uses. The same seed gives the same world only where these match (measured: switching AVX-512 off changes the
    checksum of a 40-year run)."""
    try:
        from numpy._core._multiarray_umath import __cpu_features__ as features
        cpu = sorted(k for k, on in features.items() if on)
    except ImportError:  # the private module moved: record that the features are unknown
        cpu = ["unknown"]
    return {"python": ".".join(map(str, sys.version_info[:2])), "numpy": np.__version__,
            "machine": platform.machine(), "cpu_features": cpu}


class World:
    def __init__(self, engine: Engine, state: WorldState, library: ParameterLibrary, seed: int,
                 start_year: int = 2025, params: Mapping[str, float] | None = None,
                 keep_snapshots: bool = True):
        missing = {p.name for p in engine.parameters()} - set(library.parameters)
        if missing:
            raise ValueError(f"parameter library '{library.version}' lacks {sorted(missing)}")
        if state.schema is not engine.schema and state.schema.names() != engine.schema.names():
            raise ValueError("state and engine use different schemas")
        self.engine = engine
        self.state = state
        self.library = library
        self.seed = int(seed)
        self.start_year = int(start_year)
        self.year = int(start_year)
        self.params = dict(params) if params is not None else library.draw(self.seed)
        self.log = EventLog()
        self.inputs: dict[int, dict[str, Any]] = {}
        self.keep_snapshots = keep_snapshots
        self.snapshots: dict[int, bytes] = {}
        self.checksums: dict[int, str] = {}  # the state's fingerprint at the start of every term
        self._snapshot()

    # --- turns --------------------------------------------------------------
    def submit(self, country: str, payload: Any) -> None:
        """Queue a player's turn for the current year. It is logged as a decision when the year runs.

        A turn comes from a player's own AI, so it is untrusted: it must be plain data (TypeError otherwise),
        small, shallow and free of NaN and infinity (ValueError otherwise). The world keeps its own copy, so
        nothing the caller does to the payload afterwards can change the record."""
        if country not in self.state.index:
            raise KeyError(f"unknown country: {country}")
        if _depth(payload, MAX_TURN_DEPTH) > MAX_TURN_DEPTH:
            raise ValueError(f"a turn may be nested at most {MAX_TURN_DEPTH} levels deep")
        text = json.dumps(payload, allow_nan=False)  # plain, finite data only, so it can be stored and replayed
        if len(text) > MAX_TURN_BYTES:
            raise ValueError(f"a turn may be at most {MAX_TURN_BYTES} bytes; this one is {len(text)}")
        self.inputs.setdefault(self.year, {})[country] = json.loads(text)

    def _record_inputs(self, year: int) -> dict[str, TurnInput]:
        out = {}
        for country, payload in sorted(self.inputs.get(year, {}).items()):
            eid = self.log.emit(year=year, type="decision", module="players", country=country,
                                data={"turn": payload})
            out[country] = TurnInput(eid, payload)
        return out

    # --- time ---------------------------------------------------------------
    def is_term_start(self, year: int | None = None) -> bool:
        y = self.year if year is None else year
        return (y - self.start_year) % TERM_YEARS == 0

    def step(self) -> None:
        self.engine.step_year(self)
        self.year += 1
        if self.is_term_start():
            self._snapshot()

    def run(self, years: int) -> "World":
        for _ in range(years):
            self.step()
        return self

    def run_until(self, year: int) -> "World":
        while self.year < year:
            self.step()
        return self

    def checksum(self) -> str:
        return self.state.checksum()

    # --- snapshots and replay ----------------------------------------------
    def _snapshot(self) -> None:
        if self.keep_snapshots and self.is_term_start():
            self.snapshots[self.year] = self.state.to_bytes()
            self.checksums[self.year] = self.state.checksum()

    def _restart(self, start: int) -> "World":
        """A new world standing at the snapshot of year `start`, with the same turns still to come."""
        clone = World.__new__(World)
        clone.engine, clone.library, clone.seed = self.engine, self.library, self.seed
        clone.start_year, clone.year = self.start_year, start
        clone.params = dict(self.params)
        clone.state = self.state.copy()
        clone.state.load_bytes(self.snapshots[start])
        clone.log = self.log.before(start)
        clone.inputs = {y: dict(v) for y, v in self.inputs.items()}
        clone.keep_snapshots = self.keep_snapshots
        clone.snapshots = {y: b for y, b in self.snapshots.items() if y <= start}
        clone.checksums = {y: c for y, c in self.checksums.items() if y <= start}
        return clone

    def replay_to(self, year: int) -> "World":
        """A new world that restarts from the latest snapshot at or before `year` and runs to `year`."""
        starts = [y for y in self.snapshots if y <= year]
        if not starts:
            raise ValueError(f"no snapshot at or before {year}")
        return self._restart(max(starts)).run_until(year)

    def verify(self) -> int | None:
        """Replay every recorded term from its own snapshot. Returns the first year whose fingerprint is not
        reproduced, or None when the whole record is: the check to run before trusting a saved match."""
        years = sorted(self.snapshots)
        for start, end in zip(years, years[1:]):
            if self._restart(start).run_until(end).checksum() != self.checksums.get(end):
                return end
        return None

    # --- persistence ----------------------------------------------------------
    def save(self, directory: Path) -> None:
        d = Path(directory)
        (d / "snapshots").mkdir(parents=True, exist_ok=True)
        meta = {
            "seed": self.seed,
            "start_year": self.start_year,
            "year": self.year,
            "engine": self.engine.signature,
            "parameter_library": self.library.version,
            "params": self.params,
            "countries": list(self.state.countries),
            "identities": [list(n) for n in self.state.groups.identity_names],
            "inputs": {str(y): v for y, v in self.inputs.items()},
            "keep_snapshots": self.keep_snapshots,
            "checksums": {str(y): c for y, c in self.checksums.items()},
            "platform": platform_fingerprint(),
        }
        (d / "world.json").write_text(json.dumps(meta, indent=1, sort_keys=True))
        (d / "state.npz").write_bytes(self.state.to_bytes())
        for y, b in self.snapshots.items():
            (d / "snapshots" / f"{y}.npz").write_bytes(b)
        self.log.to_jsonl(d / "events.jsonl")

    @classmethod
    def load(cls, directory: Path, engine: Engine, library: ParameterLibrary) -> "World":
        d = Path(directory)
        meta = json.loads((d / "world.json").read_text())
        if meta["engine"] != engine.signature:
            raise VersionMismatch(f"world was made with {meta['engine']}, not {engine.signature}")
        if meta["parameter_library"] != library.version:
            raise VersionMismatch(f"world uses parameter library {meta['parameter_library']}, not {library.version}")
        countries = meta["countries"]
        groups = GroupIndex.build(countries, dict(zip(countries, meta["identities"])))
        state = WorldState(engine.schema, countries, groups)
        state.load_bytes((d / "state.npz").read_bytes())
        w = cls.__new__(cls)
        w.engine, w.library, w.state = engine, library, state
        w.seed, w.start_year, w.year = meta["seed"], meta["start_year"], meta["year"]
        w.params = meta["params"]
        w.inputs = {int(y): v for y, v in meta["inputs"].items()}
        w.keep_snapshots = meta["keep_snapshots"]
        w.snapshots = {int(p.stem): p.read_bytes() for p in sorted((d / "snapshots").glob("*.npz"))}
        w.checksums = {int(y): c for y, c in meta.get("checksums", {}).items()}
        w.log = EventLog.from_jsonl(d / "events.jsonl")
        made_on = meta.get("platform")
        if made_on and made_on != platform_fingerprint():
            warnings.warn("this world was made on a different platform, so continuing or replaying it may differ in "
                          f"the last digits; run verify() to check. Made on: {made_on}", stacklevel=2)
        return w
