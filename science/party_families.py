"""Where each party family stands, measured: raw/vparty.RData + raw/parlgov-partyfacts.csv -> data/party_families.csv

V-Party (V-Dem) asks country experts where each party stood at each election: economic left and right,
welfare, immigration, minority rights, religion and more. It names no party families. ParlGov sorts parties
into eight families. The two are joined here by country and party name (English name first, then the short
name), which finds a family for about 320 parties in 37 countries, nearly all in Europe and the rich
democracies. For each party the last election from 2000 on is taken, so every party counts once.

The table gives, per family, the number of parties and the mean and spread of each measure. The measures are
V-Party's own scales: a point estimate of a latent position, where 0 is the middle of all parties in the
dataset. Higher means: economically more to the right; for universal welfare; for immigration; for equal
rights of LGBT people; less use of religion to justify positions; for minority rights against the will of the
majority; against the idea that the nation's culture is superior; for women in work; for pluralism; more
anti-elite talk. These directions are as the main session remembers V-Party's codebook and as the
families' order confirms (the nationalist family is lowest on immigration, the Christian democratic on
secular); they have not been read against the codebook itself. Run from the science folder."""
import re
from pathlib import Path

import pandas as pd
import pyreadr

HERE = Path(__file__).resolve().parent
MEASURES = {"v2pariglef": "economy_right", "v2pawelf": "universal_welfare", "v2paimmig": "for_immigration",
            "v2palgbt": "for_lgbt_equality", "v2parelig": "secular", "v2paminor": "for_minority_rights",
            "v2paculsup": "against_cultural_superiority", "v2pawomlab": "for_women_in_work",
            "v2paplur": "for_pluralism", "v2paanteli": "anti_elite"}
FAMILIES = {"eco": "ecological", "com": "left", "soc": "social_democratic", "lib": "liberal",
            "chr": "christian_democratic", "con": "conservative", "right": "nationalist", "agr": "agrarian"}


def norm(s) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def main() -> None:
    v = list(pyreadr.read_r(str(HERE / "raw" / "vparty.RData")).values())[0]
    g = pd.read_csv(HERE / "raw" / "parlgov-partyfacts.csv")
    by_name = dict(zip(g["country"] + "|" + g["party_name_english"].map(norm), g["family"]))
    by_short = dict(zip(g["country"] + "|" + g["party_name_short"].map(norm), g["family"]))
    v["family"] = ((v["country_text_id"] + "|" + v["v2paenname"].map(norm)).map(by_name)
                   .fillna((v["country_text_id"] + "|" + v["v2pashname"].map(norm)).map(by_short)))
    last = (v[(v["year"] >= 2000) & v["family"].isin(FAMILIES)].sort_values("year").groupby("v2paid").tail(1))
    rows = []
    for code, name in FAMILIES.items():
        f = last[last["family"] == code]
        row = {"family": name, "parlgov_code": code, "parties": len(f), "countries": f["country_text_id"].nunique()}
        for var, label in MEASURES.items():
            row[label] = round(float(f[var].mean()), 2)
            row[label + "_sd"] = round(float(f[var].std()), 2)
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "data" / "party_families.csv", index=False)
    print(out[["family", "parties", "countries", *MEASURES.values()]].to_string(index=False))


if __name__ == "__main__":
    main()
