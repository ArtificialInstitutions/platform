"""Record: the last step of each year. World totals, warnings when a country leaves the range the equations
were fitted on, and turning points: the years in which a country's own figures cross a line (decision 62).

Turning points are read off figures the engine already has. Nothing here changes the world. The lines are
design choices: they decide when something is worth showing, not what happens."""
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


GROWN = (1.5, 2.0, 3.0, 4.0)   # prosperity: income per person reaches this many times its level of 2025
FALLEN = (0.10, 0.20, 0.30)    # poverty: income per person is this far below its own highest level so far
HALVING_FROM = 0.02            # prosperity: extreme poverty halves since 2025, where at least 2% of people were in it
RISE, RISE_POINTS = 1.5, 0.02  # poverty: extreme poverty half as high again as its lowest level so far, and 2 points up


class Record(Module):
    name = "record"
    slot = Slot.RECORD
    reads = frozenset({"population", "gdp_pc", "co2_pc", "warming", "world_co2", "extreme_poverty", "life_satisfaction",
                       "life_expectancy", "fertility", "polyarchy", "civil_war", "interstate_war", "extra_debt",
                       "conflict_death_rate",
                       "record:income_start", "record:poverty_start"})
    writes = frozenset({"record:democracy", "record:warned", "record:income_line", "record:income_peak",
                        "record:slump_line", "record:poverty_low", "record:poverty_flags"})
    event_types = frozenset({"indicator", "warning", "threshold"})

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
        self.turning_points(ctx)

    def turning_points(self, ctx):
        st = ctx.state
        income, start = st["gdp_pc"], st["record:income_start"]

        def tell(kind, i, measure, magnitude, **data):
            ctx.emit("threshold", country=st.countries[i], magnitude=float(magnitude),
                     data={"kind": kind, "measure": measure, **data})

        line = st["record:income_line"].astype(np.int64)
        for k, times in enumerate(GROWN, 1):
            hit = (income >= times * start) & (line < k)
            for i in np.flatnonzero(hit):
                tell("prosperity", i, "income", times, times=times, income=round(float(income[i])))
            line = np.where(hit, k, line)
        st["record:income_line"] = line.astype(float)

        peak = np.maximum(st["record:income_peak"], income)
        slump = np.where(income >= peak, 0, st["record:slump_line"].astype(np.int64))  # a new high clears the slate
        for k, share in enumerate(FALLEN, 1):
            hit = (income <= (1.0 - share) * peak) & (slump < k)
            for i in np.flatnonzero(hit):
                tell("poverty", i, "income", share, below_peak_percent=round(share * 100), income=round(float(income[i])))
            slump = np.where(hit, k, slump)
        st["record:income_peak"], st["record:slump_line"] = peak, slump.astype(float)

        poor, first = st["extreme_poverty"], st["record:poverty_start"]
        flags = st["record:poverty_flags"].astype(np.int64)
        halved = (first >= HALVING_FROM) & (poor <= first / 2.0) & ((flags & 1) == 0)
        for i in np.flatnonzero(halved):
            tell("prosperity", i, "extreme_poverty", poor[i], percent=round(float(poor[i]) * 100, 1),
                 percent_2025=round(float(first[i]) * 100, 1))
        flags = np.where(halved, flags | 1, flags)
        low = st["record:poverty_low"]
        flags = np.where(poor <= low, flags & ~2, flags)       # a new low clears the slate
        low = np.minimum(low, poor)
        rising = (poor >= RISE * low) & (poor - low >= RISE_POINTS) & ((flags & 2) == 0)
        for i in np.flatnonzero(rising):
            tell("poverty", i, "extreme_poverty", poor[i], percent=round(float(poor[i]) * 100, 1),
                 low_percent=round(float(low[i]) * 100, 1))
        st["record:poverty_low"], st["record:poverty_flags"] = low, np.where(rising, flags | 2, flags).astype(float)
