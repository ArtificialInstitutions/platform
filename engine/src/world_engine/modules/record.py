"""Record: the last step of each year. World totals, and warnings when a country
leaves the range the equations were fitted on."""
from __future__ import annotations

import numpy as np

from ..module import Module, Slot

# bit: (field, test, message)
RANGES = {
    1: ("gdp_pc", lambda v: v > 250_000, "income above any country in the data"),
    2: ("gdp_pc", lambda v: v < 400, "income below any country in the data"),
    4: ("fertility", lambda v: v < 0.8, "fertility below any country in the data"),
    8: ("life_expectancy", lambda v: v > 95, "life expectancy beyond any country in the data"),
    16: ("extra_debt", lambda v: v > 250, "added debt beyond anything in modern history"),
}


class Record(Module):
    name = "record"
    slot = Slot.RECORD
    reads = frozenset({"population", "gdp_pc", "co2_pc", "warming", "world_co2", "extreme_poverty", "life_satisfaction",
                       "life_expectancy", "fertility", "polyarchy", "civil_war", "interstate_war", "extra_debt",
                       "conflict_death_rate"})
    writes = frozenset({"record:democracy", "record:warned"})
    event_types = frozenset({"indicator", "warning"})

    def step(self, ctx):
        st = ctx.state
        pop = st["population"]
        w = pop / pop.sum()
        ctx.emit("indicator", data={
            "population_bn": round(float(pop.sum()) / 1e9, 4),
            "income_pc": round(float(np.sum(st["gdp_pc"] * w)), 1),
            "life_expectancy": round(float(np.sum(st["life_expectancy"] * w)), 2),
            "fertility": round(float(np.sum(st["fertility"] * w)), 3),
            "extreme_poverty_bn": round(float(np.sum(st["extreme_poverty"] * pop)) / 1e9, 4),
            "life_satisfaction": round(float(np.sum(st["life_satisfaction"] * w)), 3),
            "co2_gt": round(float(st["world_co2"]), 2),
            "warming_c": round(float(st["warming"]), 3),
            "democracies": int(np.sum(st["polyarchy"] >= 0.5)),
            "people_in_democracies_share": round(float(np.sum(w * (st["polyarchy"] >= 0.5))), 4),
            "civil_wars": int(np.sum(st["civil_war"] > 0)),
            "interstate_wars": int(np.sum(np.triu(st["interstate_war"] > 0, 1))),
            "conflict_deaths": int(np.sum(st["conflict_death_rate"] * pop / 1e5)),
        })
        warned = st["record:warned"].astype(np.int64)
        for bit, (field, test, message) in RANGES.items():
            hit = test(st[field]) & ((warned & bit) == 0)
            for i in np.flatnonzero(hit):
                ctx.emit("warning", country=st.countries[i], magnitude=float(st[field][i]),
                         data={"kind": "outside_fitted_range", "field": field, "message": message})
            warned = np.where(hit, warned | bit, warned)
        st["record:warned"] = warned.astype(float)
        st["record:democracy"] = (st["polyarchy"] >= 0.5).astype(float)
