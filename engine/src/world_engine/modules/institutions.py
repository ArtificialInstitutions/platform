"""Institutions v0: nine V-Dem indices that drift, snap and recover.

Estimated in science/estimate/institutions.py. In logit space, each index has a
latent level that returns slowly towards its 2025 anchor and takes yearly
shocks. A shock is a whole row of real yearly changes from 1960-2025, drawn
from the 150 changes that started nearest to the country's own polyarchy and income (a
nearest-neighbour bootstrap, Lall and Sharma 1996) and centred: consolidated
democracies and closed autocracies move little, regimes in between move more,
and the heavy tails (coups, revolutions, sudden openings) and the way indices
move together are those of history. The volatility drawn for each world scales
the shocks.

Policy shifts the index itself, for as long as the policy holds (each block's
ramp sets how fast): cancelling elections empties democracy at once, and
restoring them brings it back. Civil war pulls physical integrity down while it
lasts.
"""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree

from ..module import Module, Slot
from ..policy.catalogue import INSTITUTION_INDICES
from ..science import Science
from .common import design, sigmoid

NEIGHBOURS = 150


BREAK = 0.1  # a change of the electoral democracy index in one year, from the draw alone, that is told as news


class Institutions(Module):
    name = "institutions"
    slot = Slot.INSTITUTIONS
    reads = frozenset({"civil_war", "interstate_wars", "income_2011", *[f"anchor:{i}" for i in INSTITUTION_INDICES],
                       *[f"channel:institution:{i}" for i in INSTITUTION_INDICES]})
    writes = frozenset({*INSTITUTION_INDICES, *[f"latent:{i}" for i in INSTITUTION_INDICES]})
    event_types = frozenset({"threshold", "shock"})

    def __init__(self, science: Science):
        t = science.tables["institutions"]
        order = [t["indices"].index(i) for i in INSTITUTION_INDICES]
        self.rows = np.asarray(t["changes_by_level"], dtype=float)[:, order]
        self.levels = np.asarray(t["change_levels"], dtype=np.float32)
        self.incomes = np.asarray(t["change_log_incomes"], dtype=np.float32)
        self.labels = list(t["change_labels"])
        # one unit of distance: the spread of each across the real changes
        self.level_sd, self.income_sd = float(self.levels.std()), float(self.incomes.std())
        self.tree = cKDTree(np.column_stack([self.levels / self.level_sd, self.incomes / self.income_sd]).astype(float))
        self.central_sd = {i: science[f"institutions.{i}_shock_sd"].central for i in INSTITUTION_INDICES}
        self.parameters = (*science.prefixed("institutions."),
                           design("institutions.war_physical_integrity", "logit points", -1.5, -0.8, -0.3,
                                  "Physical integrity falls during civil wars (V-Dem; to be estimated from the "
                                  "panel).", "Pull on the physical integrity anchor while a civil war lasts"))

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        n = len(st.countries)
        m, k = len(self.rows), NEIGHBOURS
        # Each country draws one real year of history from the k changes that started nearest to it in
        # electoral democracy and in income. Income matters: at one level of democracy, a fall of the index is
        # ten times as frequent in poor countries as in rich ones, and before 2 December 2026 the draw went by
        # level alone, so a rich democracy could draw a poor country's coup.
        income = np.log(np.maximum(st["income_2011"], 1.0))
        _, near = self.tree.query(np.column_stack([st["polyarchy"] / self.level_sd, income / self.income_sd]), k=k)
        # Which of its k rows: every row of history gets a number for the year and every country an offset; a
        # country takes the row of its k with the smallest sum. The number belongs to the row, not to its place
        # among the k, so two worlds with the same seed that differ a little still draw the same year of
        # history unless that row left one of them. Each year the numbers are new, so every row has the same
        # chance over time.
        number, offset = rng.random(m), rng.random(n)
        pick = near[np.arange(n), ((number[near] + offset[:, None]) % 1.0).argmin(axis=1)]
        shocks = self.rows[pick] - self.rows[near].mean(axis=1)  # one real row per country, shared by its indices
        war = (st["civil_war"] > 0).astype(float)
        for j, idx in enumerate(INSTITUTION_INDICES):
            anchor = st[f"anchor:{idx}"]
            if idx == "physical_integrity":
                anchor = anchor + p["institutions.war_physical_integrity"] * war
            z = st[f"latent:{idx}"]
            phi = p[f"institutions.{idx}_fade"]
            scale = p[f"institutions.{idx}_shock_sd"] / self.central_sd[idx]
            z = np.clip(anchor + phi * (z - anchor) + scale * shocks[:, j], -6.0, 6.0)
            st[f"latent:{idx}"] = z
            before = st[idx].copy()
            st[idx] = sigmoid(np.clip(z + st[f"channel:institution:{idx}"], -6.0, 6.0))
            if idx == "polyarchy":
                # a break that history dealt: how far the draw alone moved the index this year
                undrawn = sigmoid(np.clip(z - scale * shocks[:, j] + st[f"channel:institution:{idx}"], -6.0, 6.0))
                dealt = st[idx] - undrawn
                for i in np.flatnonzero(np.abs(dealt) >= BREAK):
                    ctx.emit("shock", country=st.countries[i], magnitude=float(dealt[i]),
                             data={"kind": "democracy_falls" if dealt[i] < 0 else "democracy_opens",
                                   "index": "polyarchy", "before": round(float(before[i]), 3),
                                   "after": round(float(st[idx][i]), 3), "dealt": True,
                                   "from_history": self.labels[int(pick[i])]})
                for i in np.flatnonzero((before >= 0.5) != (st[idx] >= 0.5)):
                    ctx.emit("threshold", country=st.countries[i], magnitude=float(st[idx][i]),
                             data={"kind": "polyarchy_above_half" if st[idx][i] >= 0.5 else "polyarchy_below_half", "index": "polyarchy"})
