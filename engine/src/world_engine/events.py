"""The event log: everything that happens, with its causes attached.

The broadcast, the newspaper, turning points, replays and the research archive
all read from this one append-only log.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Iterator

EVENT_TYPES = frozenset({
    "decision",       # a player's turn, as submitted
    "policy_change",  # an instrument setting changed by the interpreter
    "effect",         # a measurable change a module attributes to a cause
    "shock",          # pandemic, financial crisis, drought, price shock, breakthrough
    "threshold",      # an indicator crossed a meaningful line
    "treaty",
    "protest",
    "conflict",
    "migration",
    "warning",        # e.g. an emulator used outside its training range
    "indicator",      # end-of-year summary values
})


@dataclass(frozen=True)
class Event:
    id: int
    year: int
    type: str
    module: str
    country: str | None = None
    magnitude: float | None = None
    data: dict = field(default_factory=dict)
    causes: tuple[int, ...] = ()


class EventLog:
    def __init__(self, events: Iterable[Event] = ()):
        self._events: list[Event] = []
        for e in events:
            self._append(e)

    def emit(self, *, year: int, type: str, module: str, country: str | None = None,
             magnitude: float | None = None, data: dict | None = None,
             causes: Iterable[int] = ()) -> int:
        e = Event(len(self._events), int(year), type, module, country,
                  None if magnitude is None else float(magnitude), dict(data or {}), tuple(causes))
        self._append(e)
        return e.id

    def _append(self, e: Event) -> None:
        if e.type not in EVENT_TYPES:
            raise ValueError(f"unknown event type: {e.type}")
        if e.id != len(self._events):
            raise ValueError("event ids must be consecutive")
        for c in e.causes:
            if not 0 <= c < e.id:
                raise ValueError(f"event {e.id} names cause {c}, which does not precede it")
        self._events.append(e)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[Event]:
        return iter(self._events)

    def __getitem__(self, i: int) -> Event:
        return self._events[i]

    def in_year(self, year: int) -> list[Event]:
        return [e for e in self._events if e.year == year]

    def of_type(self, type: str) -> list[Event]:
        return [e for e in self._events if e.type == type]

    def causes_of(self, event_id: int) -> list[Event]:
        """Every event that led to this one, directly or indirectly, oldest first."""
        seen, todo = set(), list(self._events[event_id].causes)
        while todo:
            c = todo.pop()
            if c not in seen:
                seen.add(c)
                todo.extend(self._events[c].causes)
        return [self._events[i] for i in sorted(seen)]

    def before(self, year: int) -> "EventLog":
        """The log up to, but not including, the given year."""
        return EventLog(e for e in self._events if e.year < year)

    def to_jsonl(self, path: Path) -> None:
        with open(path, "w") as f:
            for e in self._events:
                f.write(json.dumps(asdict(e), sort_keys=True) + "\n")

    @classmethod
    def from_jsonl(cls, path: Path) -> "EventLog":
        events = []
        with open(path) as f:
            for line in f:
                d = json.loads(line)
                d["causes"] = tuple(d["causes"])
                events.append(Event(**d))
        return cls(events)
