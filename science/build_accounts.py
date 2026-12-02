"""General government revenue in 2025, for the levels in a government's budget table:
data/imf_weo.csv -> ../engine/src/world_engine/library/accounts-2025.json

The engine counts a government's policies as changes from 2025. A finance ministry thinks in levels: how much
the state takes in and how much it spends. Revenue as a share of GDP is in the IMF's World Economic Outlook;
spending before interest then follows from the balance the engine already keeps, so the table adds up.
Run from the science folder."""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "engine" / "src" / "world_engine" / "library" / "accounts-2025.json"


def main() -> None:
    w = pd.read_csv(HERE / "data" / "imf_weo.csv")
    now = w[w["year"] == 2025].dropna(subset=["revenue"]).set_index("code")["revenue"].round(2)
    OUT.write_text(json.dumps({"source": "IMF World Economic Outlook, October 2026: general government revenue, "
                                         "% of GDP, 2025 (science/data/imf_weo.csv)",
                               "revenue_percent_of_gdp": now.to_dict()}, indent=0, sort_keys=True) + "\n")
    print(len(now), "countries; median", float(now.median()), "ITA", now.get("ITA"), "USA", now.get("USA"), "NGA", now.get("NGA"))


if __name__ == "__main__":
    main()
