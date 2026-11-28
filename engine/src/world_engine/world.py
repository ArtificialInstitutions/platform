"""A world: one simulated future, from its seed to its event log.

A world can run for a 90-minute match or for weeks. It keeps the engine and
parameter versions it was created with, saves a snapshot at the start of every
term, and can be replayed exactly from any snapshot.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from .engine import Engine
from .events import EventLog
from .groups import GroupIndex
from .module import TurnInput
from .params import ParameterLibrary
from .state import WorldState

TERM_YEARS = 4


class VersionMismatch(RuntimeError):
    pass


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
        self._snapshot()

    # --- turns --------------------------------------------------------------
    def submit(self, country: str, payload: Any) -> None:
        """Queue a player's turn for the current year. It is logged as a decision when the year runs."""
        if country not in self.state.index:
            raise KeyError(f"unknown country: {country}")
        json.dumps(payload)  # turns must be plain data, so they can be stored and replayed
        self.inputs.setdefault(self.year, {})[country] = payload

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

    def replay_to(self, year: int) -> "World":
        """A new world that restarts from the latest snapshot at or before `year` and runs to `year`."""
        starts = [y for y in self.snapshots if y <= year]
        if not starts:
            raise ValueError(f"no snapshot at or before {year}")
        start = max(starts)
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
        return clone.run_until(year)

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
        w.log = EventLog.from_jsonl(d / "events.jsonl")
        return w
