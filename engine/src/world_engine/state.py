"""The world state: every field of the schema held as a NumPy array.

All countries live in the same arrays, so a module advances the whole world in
one vectorised calculation.
"""
from __future__ import annotations

import hashlib
import io
from typing import Sequence

import numpy as np

from .groups import GroupIndex
from .schema import AGES, Level, Schema


class WorldState:
    def __init__(self, schema: Schema, countries: Sequence[str], groups: GroupIndex | None = None):
        if len(set(countries)) != len(countries):
            raise ValueError("country codes must be unique")
        self.schema = schema
        self.countries: tuple[str, ...] = tuple(countries)
        self.index = {c: i for i, c in enumerate(self.countries)}
        self.groups = groups or GroupIndex.build(self.countries)
        if self.groups.mask.shape[0] != len(self.countries):
            raise ValueError("group index does not match the countries")
        self.arrays: dict[str, np.ndarray] = {f.name: self._blank(f) for f in schema}

    def _blank(self, field) -> np.ndarray:
        n, g = len(self.countries), self.groups.slots
        if field.level is Level.GLOBAL:
            return np.array(field.default, dtype=np.float64)
        if field.level is Level.COUNTRY:
            return np.full(n, field.default, dtype=np.float64)
        if field.level is Level.GROUP:
            return np.full((n, g), field.default, dtype=np.float64)
        if field.level is Level.AGE:
            return np.full((n, AGES), field.default, dtype=np.float64)
        return np.full((n, n), field.default, dtype=np.float32)  # links: mostly empty, half precision is enough

    def __getitem__(self, name: str) -> np.ndarray:
        return self.arrays[name]

    def copy(self) -> "WorldState":
        new = WorldState.__new__(WorldState)
        new.schema, new.countries, new.index, new.groups = self.schema, self.countries, self.index, self.groups
        new.arrays = {k: v.copy() for k, v in self.arrays.items()}
        return new

    def checksum(self) -> str:
        """A fingerprint of every value; equal fingerprints mean identical worlds."""
        h = hashlib.sha256()
        for name in sorted(self.arrays):
            h.update(name.encode())
            h.update(np.ascontiguousarray(self.arrays[name]).tobytes())
        return h.hexdigest()

    def to_bytes(self) -> bytes:
        buf = io.BytesIO()
        np.savez_compressed(buf, **self.arrays)
        return buf.getvalue()

    def load_bytes(self, data: bytes) -> None:
        with np.load(io.BytesIO(data)) as z:
            for name in self.arrays:
                self.arrays[name][...] = z[name]
