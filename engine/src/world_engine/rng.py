"""Named random streams.

Every source of chance draws from its own stream, derived from the world seed,
the stream's name and the year. Because a stream depends only on those three
things, adding or changing one module never shifts another module's luck, and
any year can be replayed without saving generator states.
"""
from __future__ import annotations

import hashlib

import numpy as np


def _name_key(name: str) -> int:
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4], "big")


def stream(seed: int, name: str, year: int | None = None) -> np.random.Generator:
    key = (_name_key(name),) if year is None else (_name_key(name), int(year))
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(int(seed), spawn_key=key)))
