"""Population groups: the unit of society inside each country.

Each country is split by income quintile (5), age band (3) and place (2), and
further by identity group where the data names politically relevant groups
(Ethnic Power Relations). Countries have different numbers of identity groups,
so every country gets the same number of slots and a mask marks the slots in use.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import numpy as np

INCOME_QUINTILES = 5
AGE_BANDS = ("under 15", "15 to 64", "65 and over")
PLACES = ("cities", "countryside")
BASE_GROUPS = INCOME_QUINTILES * len(AGE_BANDS) * len(PLACES)  # 30
NO_IDENTITY = "whole population"


@dataclass(frozen=True, eq=False)
class GroupIndex:
    """Which group slot means what, for every country.

    Arrays have shape (countries, slots). `mask` is True where the slot is a real
    group. Identity is an index into `identity_names[country]`.
    """

    slots: int
    mask: np.ndarray
    income: np.ndarray
    age: np.ndarray
    place: np.ndarray
    identity: np.ndarray
    identity_names: tuple[tuple[str, ...], ...]

    @classmethod
    def build(cls, countries: Sequence[str],
              identities: Mapping[str, Sequence[str]] | None = None) -> "GroupIndex":
        identities = identities or {}
        names = tuple(tuple(identities.get(c) or (NO_IDENTITY,)) for c in countries)
        max_ids = max(len(n) for n in names)
        slots = BASE_GROUPS * max_ids
        n = len(countries)
        shape = (n, slots)
        income, age, place, ident = (np.full(shape, -1, dtype=np.int8) for _ in range(4))
        mask = np.zeros(shape, dtype=bool)
        for ci, ids in enumerate(names):
            k = 0
            for i in range(len(ids)):
                for q in range(INCOME_QUINTILES):
                    for a in range(len(AGE_BANDS)):
                        for p in range(len(PLACES)):
                            income[ci, k], age[ci, k], place[ci, k], ident[ci, k] = q, a, p, i
                            mask[ci, k] = True
                            k += 1
        for arr in (mask, income, age, place, ident):
            arr.setflags(write=False)
        return cls(slots, mask, income, age, place, ident, names)

    def groups_in(self, country_index: int) -> int:
        return int(self.mask[country_index].sum())
