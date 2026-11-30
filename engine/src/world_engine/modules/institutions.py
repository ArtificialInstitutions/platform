"""Institutions v0: nine V-Dem indices that drift, snap and recover.

Estimated in science/estimate/institutions.py. In logit space, each index has a
latent level that returns slowly towards its 2025 anchor and takes yearly
shocks. A shock is a whole row of real yearly changes from 1960-2025, drawn
from the 150 changes that started nearest to the country's own polyarchy (a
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

from ..module import Module, Slot
from ..policy.catalogue import INSTITUTION_INDICES
from ..science import Science
from .common import design, sigmoid

NEIGHBOURS = 150


class Institutions(Module):
    name = "institutions"
    slot = Slot.INSTITUTIONS
    reads = frozenset({"civil_war", "interstate_wars", *[f"anchor:{i}" for i in INSTITUTION_INDICES],
                       *[f"channel:institution:{i}" for i in INSTITUTION_INDICES]})
    writes = frozenset({*INSTITUTION_INDICES, *[f"latent:{i}" for i in INSTITUTION_INDICES]})
    event_types = frozenset({"threshold"})

    def __init__(self, science: Science):
        t = science.tables["institutions"]
        order = [t["indices"].index(i) for i in INSTITUTION_INDICES]
        rows = np.asarray(t["changes_by_level"], dtype=float)[:, order]
        self.levels = np.asarray(t["change_levels"], dtype=float)  # sorted
        k = NEIGHBOURS
        csum = np.vstack([np.zeros(len(order)), np.cumsum(rows, axis=0)])
        starts = np.clip(np.arange(len(rows)) - k // 2, 0, len(rows) - k)
        self.window_mean = (csum[starts + k] - csum[starts]) / k  # mean change of each row's neighbourhood
        self.rows = rows
        self.central_sd = {i: science[f"institutions.{i}_shock_sd"].central for i in INSTITUTION_INDICES}
        self.parameters = (*science.prefixed("institutions."),
                           design("institutions.war_physical_integrity", "logit points", -1.5, -0.8, -0.3,
                                  "Physical integrity falls during civil wars (V-Dem; to be estimated from the "
                                  "panel).", "Pull on the physical integrity anchor while a civil war lasts"))

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        n = len(st.countries)
        m, k = len(self.rows), NEIGHBOURS
        start = np.clip(np.searchsorted(self.levels, st["polyarchy"]) - k // 2, 0, m - k)
        # Each country draws one of its k rows with equal chance. The draw names the row by its position modulo
        # k, not by its place in the window, so when a country's level moves a little and the window slides by
        # a few rows, the same draw still names the same row (unless that row left the window). Two worlds with
        # the same seed then stay together until something real separates them. Before 29 November 2026 the
        # draw was a place in the window: a change of 0.0001 in the index gave an unrelated row of history, and
        # a twin world could lose a coup or gain one for no reason.
        pick = start + (rng.integers(0, k, n) - start) % k
        centre = np.clip(start + k // 2, 0, m - 1)
        shocks = self.rows[pick] - self.window_mean[centre]  # one real row per country, shared by all its indices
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
                for i in np.flatnonzero((before >= 0.5) != (st[idx] >= 0.5)):
                    ctx.emit("threshold", country=st.countries[i], magnitude=float(st[idx][i]),
                             data={"kind": "polyarchy_above_half" if st[idx][i] >= 0.5 else "polyarchy_below_half", "index": "polyarchy"})
