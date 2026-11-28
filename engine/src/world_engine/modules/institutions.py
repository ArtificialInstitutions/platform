"""Institutions v0: nine V-Dem indices that drift, snap and recover.

Estimated in science/estimate/institutions.py. In logit space, each index has a
latent level that returns slowly towards its 2025 anchor and takes yearly
shocks. A shock is a whole row of real yearly changes from 1960-2025, rescaled
per index: the heavy tails (coups, revolutions, sudden openings) and the way
indices move together are those of history.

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
        self.rows = np.asarray(t["standardised_changes"], dtype=float)[:, order]
        self.parameters = (*science.prefixed("institutions."),
                           design("institutions.war_physical_integrity", "logit points", -1.5, -0.8, -0.3,
                                  "Physical integrity falls during civil wars (V-Dem; to be estimated from the "
                                  "panel).", "Pull on the physical integrity anchor while a civil war lasts"))

    def step(self, ctx):
        st, p, rng = ctx.state, ctx.params, ctx.rng
        n = len(st.countries)
        pick = rng.integers(0, len(self.rows), n)
        shocks = self.rows[pick]  # one row of real changes per country, shared by all its indices
        war = (st["civil_war"] > 0).astype(float)
        for k, idx in enumerate(INSTITUTION_INDICES):
            anchor = st[f"anchor:{idx}"]
            if idx == "physical_integrity":
                anchor = anchor + p["institutions.war_physical_integrity"] * war
            z = st[f"latent:{idx}"]
            phi = p[f"institutions.{idx}_fade"]
            z = np.clip(anchor + phi * (z - anchor) + p[f"institutions.{idx}_shock_sd"] * shocks[:, k], -6.0, 6.0)
            st[f"latent:{idx}"] = z
            before = st[idx].copy()
            st[idx] = sigmoid(np.clip(z + st[f"channel:institution:{idx}"], -6.0, 6.0))
            if idx == "polyarchy":
                for i in np.flatnonzero((before >= 0.5) != (st[idx] >= 0.5)):
                    ctx.emit("threshold", country=st.countries[i], magnitude=float(st[idx][i]),
                             data={"kind": "democracy" if st[idx][i] >= 0.5 else "autocracy", "index": "polyarchy"})
