"""Which political currents does the world have? raw/vparty.RData -> data/party_currents.csv

    python3 science/party_currents.py

The seven party families of `party_families.py` come from ParlGov, which covers 37 mostly European democracies.
A player in Lagos, Jakarta or Lima does not find their politics there (the owner, 3 December 2026: "in Asia
christian democracy is not a thing"). This script looks at every country V-Party covers.

It takes each party at its last election since 2005 with at least 5% of the votes or the seats (955 parties in
165 countries), and the ten positions V-Party's country experts gave it. It sorts the parties into ten groups
by those positions alone (k-means on the standardised measures; no label, no region and no name is used) and
then gives each group the name of the current it resembles most, by the signs written in PROTOTYPES below.

What is measured: that these groups exist, where each stands, and in which regions each is common.
What is the project's reading: the names, and the step from a group to an article of a constitution.
Two currents of the game are not among the ten groups, because their parties are few or small: the ecological
one (measured in party_families.py) and the free-market one in its pure, libertarian form (the nearest group is
the pro-business right, named "free_market" here).

The parties named in the file are examples for a researcher who wants to check a group. The game does not
show them: a party's place in a group is one algorithm's reading of ten expert scores.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans

HERE = Path(__file__).resolve().parent
MEASURES = {"v2pariglef": "economy_right", "v2pawelf": "universal_welfare", "v2paimmig": "for_immigration",
            "v2palgbt": "for_lgbt_equality", "v2parelig": "secular", "v2paminor": "for_minority_rights",
            "v2paculsup": "against_cultural_superiority", "v2pawomlab": "for_women_in_work",
            "v2paplur": "for_pluralism", "v2paanteli": "anti_elite"}
REGIONS = {1: "eastern_europe_central_asia", 2: "latin_america", 3: "middle_east_north_africa",
           4: "sub_saharan_africa", 5: "western_europe_north_america", 6: "asia_pacific"}
# What each current is known by, as signs on the ten measures in the order of MEASURES (0 = says nothing).
PROTOTYPES = {
    "left":              [-2, 1, 0, 0, 1, 0, 0, 1, -2, 0],   # the economy in public hands; one leading party
    "social_democratic": [-2, 2, 2, 2, 1, 2, 2, 2, 1, 0],    # left on the economy, equal rights, open
    "liberal":           [1, 0, 1, 2, 2, 2, 1, 1, 2, -1],    # market, secular, minorities protected, pluralist
    "conservative":      [1, 0, -1, 0, 0, 0, 0, 0, 1, -2],   # market, established, pluralist
    "free_market":       [2, -3, 0, -1, -1, 0, 0, -1, 0, 0],  # low taxes, welfare for those in need only
    "faith_community":   [0, 1, 0, -2, -2, -1, 0, 0, 0, 0],  # religious, a caring state, the middle on the economy
    "religious_law":     [1, -1, -2, -2, -3, -2, -2, -3, -1, 0],  # religion as the basis of law
    "nationalist":       [0, 0, -3, -1, 0, -1, -3, -1, 0, 2],  # against immigration, the nation's culture first
    "developmental":     [1, 0, 0, -1, 0, -1, -1, 0, -3, -2],  # order and a strong ruling party before contest
    "populist":          [-1, 0, 0, 0, 0, 0, 1, 0, 1, 2],     # the people against the elite
}


def main() -> None:
    v = list(pyreadr.read_r(str(HERE / "raw" / "vparty.RData")).values())[0]
    cols = list(MEASURES)
    last = v[v["year"] >= 2005].sort_values("year").groupby("v2paid").tail(1)
    last = last[(last["v2pavote"].fillna(0) >= 5) | (last["v2paseatshare"].fillna(0) >= 5)].dropna(subset=cols).copy()
    x = last[cols].to_numpy()
    z = (x - x.mean(0)) / x.std(0)
    km = KMeans(n_clusters=len(PROTOTYPES), n_init=20, random_state=1).fit(z)
    names = list(PROTOTYPES)
    proto = np.array([PROTOTYPES[n] for n in names], dtype=float)
    proto /= np.linalg.norm(proto, axis=1, keepdims=True)
    centres = km.cluster_centers_ / np.linalg.norm(km.cluster_centers_, axis=1, keepdims=True)
    group, current = linear_sum_assignment(-(centres @ proto.T))   # each group gets one name, each name one group
    name_of = {int(g): names[c] for g, c in zip(group, current)}
    fit = {names[c]: float((centres @ proto.T)[g, c]) for g, c in zip(group, current)}
    last["current"] = [name_of[int(k)] for k in km.labels_]
    in_region = last.groupby("e_regionpol_6C").size()
    rows = []
    for n in names:
        f = last[last["current"] == n]
        row = {"current": n, "parties": len(f), "countries": f["country_text_id"].nunique(), "likeness": round(fit[n], 2)}
        for code, region in REGIONS.items():   # of the parties of that region, how many are in this group
            row["share_of_" + region] = round(float((f["e_regionpol_6C"] == code).sum() / in_region[code]), 2)
        for var, label in MEASURES.items():    # in standard deviations from the middle of all parties
            row[label] = round(float(((f[var] - x.mean(0)[cols.index(var)]) / x.std(0)[cols.index(var)]).mean()), 2)
        top = f.sort_values("v2pavote", ascending=False)
        row["examples"] = "; ".join(f"{a} ({b})" for code in REGIONS
                                    for a, b in zip(top[top["e_regionpol_6C"] == code]["v2paenname"].head(3),
                                                    top[top["e_regionpol_6C"] == code]["country_text_id"].head(3)))
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "data" / "party_currents.csv", index=False)
    print(f"{len(last)} parties in {last['country_text_id'].nunique()} countries")
    print(out.drop(columns=["examples"]).to_string(index=False))


if __name__ == "__main__":
    main()
