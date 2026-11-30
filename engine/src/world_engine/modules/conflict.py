"""Conflict v0: civil wars, wars between countries, nuclear strikes, homicide.

Civil war starts and ends by the logistic models estimated in
science/estimate/conflict.py (V-Dem 1950-1988 and UCDP 1989-2025; tested on
2010-2025 in the validation report): income, population, democracy and its
square, fertility, time since the last war, wars next door, recent coups, the
share of the population in groups excluded from power (Ethnic Power
Relations), plus policy pushes on the odds. Excluding or including a group
moves the excluded share, so its effect on war comes from the estimate.
A war's yearly deaths follow the power law of UCDP war years.

Wars between countries start only when a government declares one; they end
when both sides accept a ceasefire, or by the yearly chance seen in UCDP's
wars between states, which also give the deaths per side. There are few such
wars, so their ranges are wide; everything about nuclear strikes is a design
choice sized from published scenario studies.

One uniform draw per country and year decides each event, so two worlds that
differ only in one policy face the same luck (common random numbers): the
difference between them is the policy's effect.
"""
from __future__ import annotations

import numpy as np

from ..module import Module, Slot
from ..params import Grade
from ..science import Science
from .common import design, sigmoid

# No country loses more than this share of its people to battle in a year. In UCDP 1989-2025 the deadliest
# country-year is Eritrea in 1999, at 0.8%. Without the cap, deaths drawn per side would not know the size of the
# country: a micro-state at war lost most of its population in three years.
MAX_BATTLE_DEATHS_SHARE = 0.01


class Conflict(Module):
    name = "conflict"
    slot = Slot.CONFLICT
    reads = frozenset({"income_2011", "population", "polyarchy", "fertility", "land_border", "coup_recent_start",
                       "excluded_share", "channel:excluded_share",
                       "homicide_start", "channel:conflict_onset", "channel:conflict_end", "channel:homicide",
                       "link:declare_war", "link:ceasefire", "link:nuclear_strike", "since_link:declare_war"})
    writes = frozenset({"civil_war", "war_years", "years_since_war", "war_intensity", "conflict_death_rate", "excluded_now",
                        "homicide_rate", "interstate_war", "interstate_wars", "war_damage", "nuclear_deaths_share"})
    event_types = frozenset({"conflict", "shock"})

    def __init__(self, science: Science):
        self.parameters = (
            *science.prefixed("conflict."),
            design("conflict.war_intensity_spread", "log points", 0.2, 0.4, 0.7,
                   "Year-to-year variation of deaths within a war. Design range.", "Yearly variation of war deaths"),
            design("conflict.nuclear_deaths_share", "share of population", 0.005, 0.03, 0.15,
                   "Scenario studies of nuclear exchanges range from hundreds of thousands to tens of millions "
                   "killed (Toon et al. 2007; Xia et al. 2022). Design range.", "People killed in the country struck"),
            design("conflict.nuclear_income_loss", "log points", 0.1, 0.3, 0.7,
                   "Destruction of cities and infrastructure. Design range.", "Income destroyed in the country struck"),
            design("conflict.nuclear_world_loss", "log points", 0.005, 0.03, 0.1,
                   "Trade, finance and climate effects of any nuclear use (Xia et al. 2022 for larger exchanges). "
                   "Design range.", "Income lost by every country after a nuclear strike"),
        )

    def step(self, ctx):
        st, p, rng, year = ctx.state, ctx.params, ctx.rng, ctx.year
        n = len(st.countries)
        u = rng.random(n)
        civil = st["civil_war"].copy()
        war_years, since = st["war_years"].copy(), st["years_since_war"].copy()
        inter = st["interstate_war"].astype(np.float64)
        border = st["land_border"] > 0
        neighbour = ((border & ((civil > 0)[None, :] | (inter.sum(axis=0) > 0)[None, :])).any(axis=1)).astype(float)

        lny, lnpop, dem = np.log(st["income_2011"]), np.log(np.maximum(st["population"], 1.0)), st["polyarchy"]
        excluded = np.clip(st["excluded_share"] + st["channel:excluded_share"], 0.0, 1.0)
        coup = st["coup_recent_start"] if year < 2029 else np.zeros(n)  # the coups of 2022-2024 count for three years
        onset = sigmoid(p["conflict.onset_const"] + p["conflict.onset_lny"] * lny + p["conflict.onset_lnpop"] * lnpop
                        + p["conflict.onset_polyarchy"] * dem + p["conflict.onset_polyarchy2"] * dem ** 2
                        + p["conflict.onset_fertility"] * st["fertility"]
                        + p["conflict.onset_peace_decay"] * 2.0 ** (-since / 4.0)
                        + p["conflict.onset_neighbour_war"] * neighbour + p["conflict.onset_coup_recent"] * coup
                        + p["conflict.onset_excluded"] * excluded
                        + st["channel:conflict_onset"])
        ending = sigmoid(p["conflict.end_const"] + p["conflict.end_lny"] * lny + p["conflict.end_lnpop"] * lnpop
                         + p["conflict.end_polyarchy"] * dem + p["conflict.end_duration_log"] * np.log1p(war_years)
                         + st["channel:conflict_end"])
        starts = (civil == 0) & (u < onset)
        ends = (civil > 0) & (u < ending)
        # a new war's yearly deaths: a power law above 1,000 (UCDP), capped as a share of the population
        intensity = st["war_intensity"].copy()
        size = 1000.0 * rng.random(n) ** (-1.0 / p["conflict.deaths_tail"])
        size = np.minimum(size, MAX_BATTLE_DEATHS_SHARE * st["population"])
        intensity = np.where(starts, size / np.maximum(st["population"], 1.0) * 1e5, intensity)
        civil = np.where(starts, 1.0, np.where(ends, 0.0, civil))
        war_years = np.where(civil > 0, war_years + 1, 0.0)
        since = np.where(civil > 0, 0.0, since + 1)
        for i in np.flatnonzero(starts):
            ctx.emit("conflict", country=st.countries[i], magnitude=float(onset[i]),
                     data={"kind": "civil_war_start", "chance": round(float(onset[i]), 4)})
        for i in np.flatnonzero(ends):
            ctx.emit("conflict", country=st.countries[i], magnitude=float(st["war_years"][i]),
                     data={"kind": "civil_war_subsides", "years": int(st["war_years"][i])})
        spread = np.exp(rng.normal(0.0, p["conflict.war_intensity_spread"], n))
        deaths = np.where(civil > 0, intensity * spread, 0.0)

        # wars between countries
        declared = (st["link:declare_war"] > 0) & (st["since_link:declare_war"] == year)
        nuclear = st["link:nuclear_strike"] > 0
        new_war = (declared | nuclear) & (inter == 0)
        inter = np.where(new_war | new_war.T, 1.0, inter)
        offers = st["link:ceasefire"] > 0
        u_pair = rng.random((n, n))
        u_pair = np.triu(u_pair, 1) + np.triu(u_pair, 1).T
        ended = (inter > 0) & ~(new_war | new_war.T) & ((offers & offers.T) | (u_pair < p["conflict.interstate_end"]))
        for i, j in zip(*np.nonzero(np.triu(new_war | new_war.T))):
            ctx.emit("conflict", country=st.countries[i], data={"kind": "interstate_war_start",
                                                                 "between": [st.countries[i], st.countries[j]]})
        for i, j in zip(*np.nonzero(np.triu(ended))):
            ctx.emit("conflict", country=st.countries[i], data={
                "kind": "interstate_war_end", "between": [st.countries[i], st.countries[j]],
                "by": "ceasefire" if offers[i, j] and offers[j, i] else "exhaustion or settlement"})
        inter = np.where(ended, 0.0, inter)
        wars = inter.sum(axis=1)
        side_deaths = np.exp(rng.normal(p["conflict.interstate_deaths"], 0.8, n)) * wars
        deaths = deaths + side_deaths / np.maximum(st["population"], 1.0) * 1e5
        deaths = np.minimum(deaths, MAX_BATTLE_DEATHS_SHARE * 1e5)  # all of a country's wars together

        struck = nuclear.any(axis=0)
        strikes = nuclear.sum(axis=0)
        damage = np.where(struck, p["conflict.nuclear_income_loss"], 0.0)
        if nuclear.any():
            damage = damage + p["conflict.nuclear_world_loss"] * float(nuclear.sum())
            for i, j in zip(*np.nonzero(nuclear)):
                ctx.emit("shock", country=st.countries[j], magnitude=float(p["conflict.nuclear_deaths_share"]),
                         data={"kind": "nuclear_strike", "by": st.countries[i], "on": st.countries[j]})
        st["nuclear_deaths_share"] = np.minimum(strikes * p["conflict.nuclear_deaths_share"], 0.9)
        st["war_damage"] = damage
        st["civil_war"], st["war_years"], st["years_since_war"] = civil, war_years, since
        st["war_intensity"] = intensity
        st["excluded_now"] = excluded
        st["conflict_death_rate"] = deaths
        st["interstate_war"] = inter
        st["interstate_wars"] = wars
        st["homicide_rate"] = st["homicide_start"] * np.exp(st["channel:homicide"])
