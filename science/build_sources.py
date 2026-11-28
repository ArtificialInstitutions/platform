"""Tidy the datasets the owner downloaded by hand into science/data/.

    python3 build_sources.py

Inputs in science/raw/new/ (not committed; see docs/data/sources.md for each citation):
  GEDEvent_v26_1.csv        UCDP Georeferenced Event Dataset 26.1
  EPR-2021.csv              Ethnic Power Relations core dataset 2021
  IMF-WEO.csv               IMF World Economic Outlook database, October 2026
  WPP2024_Summary-of-Results.pdf   UN World Population Prospects 2024, Summary of Results

Outputs:
  data/gw_to_iso3.csv       Gleditsch-Ward state codes to ISO 3166 alpha-3
  data/conflict_ucdp.csv    battle deaths by country and year, 1989-2025, by type of violence
  data/interstate_ucdp.csv  deaths in wars between states, by pair of states and year
  data/epr_groups.csv       politically relevant identity groups, their size and access to power
  data/epr_country.csv      excluded and discriminated population shares by country and year
  data/imf_weo.csv          public finance and growth by country and year, 1980-2031 (IMF projections after 2025)
  benchmarks/wpp2024_population.csv  UN projections of population by country: 2024, 2054, 2100, peak
"""
from __future__ import annotations

import json
import re
import subprocess
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import raw_manifest

SCIENCE = Path(__file__).resolve().parent
RAW = SCIENCE / "raw" / "new"
DATA = SCIENCE / "data"
BENCH = SCIENCE / "benchmarks"
PROTO = SCIENCE.parent / "prototype" / "site" / "countries.json"

# Gleditsch-Ward codes whose names do not match the engine's country names
GW_OVERRIDES = {2: "USA", 200: "GBR", 115: "SUR", 316: "CZE", 346: "BIH", 640: "TUR", 731: "PRK", 732: "KOR", 860: "TLS"}
GW_IGNORE = {265, 315, 347, 511, 680, 711}  # East Germany, Czechoslovakia, Kosovo, Zanzibar, South Yemen, Tibet
EXCLUDED = {"POWERLESS", "DISCRIMINATED", "SELF-EXCLUSION"}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[^a-z ]", " ", s)
    stop = {"the", "of", "republic", "rep", "kingdom", "state", "states", "democratic", "people", "peoples",
            "islamic", "federal", "arab", "united"}
    return " ".join(w for w in s.split() if w not in stop)


def gw_map(ged: pd.DataFrame, epr: pd.DataFrame) -> dict[int, str]:
    proto = json.loads(PROTO.read_text())["countries"]
    by_name = {_norm(c["name"]): c["code"] for c in proto}
    names = {**dict(zip(epr.gwid, epr.statename)), **dict(zip(ged.country_id, ged.country))}
    out = {}
    for gw, name in names.items():
        gw = int(gw)
        if gw in GW_IGNORE:
            continue
        key = _norm(name)
        code = GW_OVERRIDES.get(gw) or (by_name.get(key) if key else None)
        if code is None:
            raise ValueError(f"no ISO code for Gleditsch-Ward {gw} {name}")
        out[gw] = code
    twice = pd.Series(out).value_counts()
    twice = twice[twice > 1]
    allowed = {"DEU", "SRB", "YEM", "VNM"}  # predecessor states share a code with their successor
    if set(twice.index) - allowed:
        raise ValueError(f"several Gleditsch-Ward codes map to {sorted(set(twice.index) - allowed)}")
    pd.DataFrame(sorted(out.items()), columns=["gwno", "code"]).to_csv(DATA / "gw_to_iso3.csv", index=False)
    return out


def ucdp(ged: pd.DataFrame, gw: dict[int, str]):
    g = ged.copy()
    g["code"] = g.country_id.map(gw)
    # UCDP places events in Gaza and the West Bank under Israel; the engine has Palestine as its own country
    gaza = g.longitude.between(34.2, 34.6) & g.latitude.between(31.2, 31.6)
    west_bank = g.longitude.between(34.88, 35.6) & g.latitude.between(31.35, 32.55) & (g.longitude > 35.0 - (g.latitude - 31.35) * 0.1)
    g.loc[(g.code == "ISR") & (gaza | west_bank), "code"] = "PSE"
    g = g.dropna(subset=["code"])
    # a state-based dyad between two governments is a war between states; the rest is inside one country
    g["interstate"] = (g.type_of_violence == 1) & g.side_b.str.startswith("Government of")
    g["q4"] = (pd.to_datetime(g.date_end.str[:10], errors="coerce").dt.month >= 10) * g.best  # deaths in Oct-Dec
    kind = np.select([g.interstate, g.type_of_violence == 1, g.type_of_violence == 2],
                     ["interstate", "state_intra", "nonstate"], "onesided")
    g["kind"] = kind
    cy = g.pivot_table(index=["code", "year"], columns="kind", values="best", aggfunc="sum", fill_value=0)
    cy = cy.reindex(columns=["state_intra", "interstate", "nonstate", "onesided"], fill_value=0)
    cy["total"] = cy.sum(axis=1)
    q4 = g[g.kind == "state_intra"].groupby(["code", "year"]).q4.sum().rename("intra_deaths_q4")
    cy = cy.join(q4).fillna({"intra_deaths_q4": 0}).reset_index()
    cy.to_csv(DATA / "conflict_ucdp.csv", index=False)

    i = g[g.interstate].copy()
    i["side_b_gw"] = pd.to_numeric(i.gwnob, errors="coerce")
    i["a"] = pd.to_numeric(i.gwnoa.astype(str).str.split(",").str[0], errors="coerce").map(gw)
    i["b"] = i.side_b_gw.map(gw)
    i = i.dropna(subset=["a", "b"])
    pairs = i.groupby(["a", "b", "year"]).agg(deaths=("best", "sum"), deaths_q4=("q4", "sum")).reset_index()
    pairs.to_csv(DATA / "interstate_ucdp.csv", index=False)
    return cy, pairs


def epr(e: pd.DataFrame, gw: dict[int, str]):
    e = e[e.gwid.isin(gw)].copy()
    e["code"] = e.gwid.map(gw)
    e[["code", "from", "to", "group", "gwgroupid", "size", "status"]].to_csv(DATA / "epr_groups.csv", index=False)
    rows = []
    for r in e.itertuples():
        for y in range(int(r._3), int(r.to) + 1):
            rows.append((r.code, y, r.size, r.status))
    long = pd.DataFrame(rows, columns=["code", "year", "size", "status"])
    agg = long.groupby(["code", "year"]).apply(
        lambda d: pd.Series({"excluded_share": d.loc[d.status.isin(EXCLUDED), "size"].sum(),
                             "discriminated_share": d.loc[d.status == "DISCRIMINATED", "size"].sum(),
                             "groups": len(d)}), include_groups=False).reset_index()
    agg.to_csv(DATA / "epr_country.csv", index=False)
    return agg


def weo(w: pd.DataFrame):
    w = w.copy()
    w["code"] = w.SERIES_CODE.str.split(".").str[0]
    w["ind"] = w.SERIES_CODE.str.split(".").str[1]
    keep = {"GGXWDG_NGDP": "debt", "GGR_NGDP": "revenue", "GGX_NGDP": "expenditure", "GGXONLB_NGDP": "primary_balance",
            "GGXCNL_NGDP": "overall_balance", "PCPIPCH": "inflation", "NGDP_RPCH": "growth",
            "NGDPRPPPPC": "gdp_pc_ppp_const", "LUR": "unemployment", "BCA_NGDPD": "current_account"}
    w = w[w.ind.isin(keep)]
    years = [c for c in w.columns if c.isdigit()]
    long = w.melt(id_vars=["code", "ind"], value_vars=years, var_name="year", value_name="value").dropna()
    long["year"] = long.year.astype(int)
    wide = long.pivot_table(index=["code", "year"], columns="ind", values="value").rename(columns=keep).reset_index()
    wide["projection"] = wide.year > 2025
    wide.to_csv(DATA / "imf_weo.csv", index=False)
    return wide


def wpp_table_a2():
    txt = subprocess.run(["pdftotext", "-layout", "-f", "61", "-l", "80", str(RAW / "WPP2024_Summary-of-Results.pdf"),
                          "-"], capture_output=True, text=True).stdout
    proto = json.loads(PROTO.read_text())["countries"]
    by_name = {_norm(c["name"]): c["code"] for c in proto}
    extra = {"turkiye": "TUR", "viet nam": "VNM", "russian": "RUS", "korea": "KOR", "dem korea": "PRK", "dem rep korea": "PRK",
             "iran": "IRN", "syrian": "SYR", "lao": "LAO", "bolivia": "BOL", "venezuela": "VEN", "tanzania": "TZA",
             "moldova": "MDA", "cote d ivoire": "CIV", "congo": "COG", "dem congo": "COD", "micronesia": "FSM",
             "china taiwan province china": "TWN", "state palestine": "PSE", "cabo verde": "CPV", "czechia": "CZE",
             "eswatini": "SWZ", "gambia": "GMB", "bahamas": "BHS", "netherlands": "NLD", "kingdom": "GBR",
             "america": "USA", "russian federation": "RUS", "lao dem": "LAO", "st vincent and grenadines": "VCT", "brunei darussalam": "BRN", "timor leste": "TLS", "sao tome principe": "STP"}
    rows, seen, prev = [], {}, ""
    pat = re.compile(r"^\s*([A-Za-zÀ-ÿ'’().,\- ]+?)\s{2,}([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+(\d{4}|Beyond 2100)\s+([\d,]+)\s*$")
    for line in txt.splitlines():
        m = pat.match(line)
        if not m:
            if line.strip():
                prev = line.strip()
            continue
        name = m.group(1).strip()
        # long names wrap onto two lines: "Bolivia (Plurinational State" / "of)   7,801 ..."
        if prev and not re.search(r"\d", prev) and (prev.count("(") > prev.count(")") or prev.endswith((" of", " the", "-"))):
            name = prev[:-1] + name if prev.endswith("-") else f"{prev} {name}"
        prev = ""
        n = _norm(name.replace("’", "'").replace("'s", ""))
        code = {"World": "WLD", "United Kingdom": "GBR"}.get(name) or (by_name.get(n) or extra.get(n) if n else None)
        if code is None:
            continue
        if code in seen and seen[code] != name:
            raise ValueError(f"UN WPP: {name!r} and {seen[code]!r} both map to {code}")
        seen[code] = name
        num = lambda s: float(s.replace(",", "")) * 1000
        rows.append({"code": code, "name": name, "pop_1995": num(m.group(2)), "pop_2024": num(m.group(3)),
                     "pop_2054": num(m.group(4)), "pop_2100": num(m.group(5)),
                     "peak_year": None if m.group(6).startswith("Beyond") else int(m.group(6)),
                     "peak_pop": num(m.group(7))})
    b = pd.DataFrame(rows).drop_duplicates("code")
    BENCH.mkdir(exist_ok=True)
    b.to_csv(BENCH / "wpp2024_population.csv", index=False)
    return b


def wpp_indicators() -> pd.DataFrame:
    """UN WPP 2024, medium variant, 2024-2100: mid-year population, fertility, life expectancy and net migration
    for every country, from the compact demographic indicators workbook (CC BY 3.0 IGO)."""
    import openpyxl
    wb = openpyxl.load_workbook(RAW / "WPP2024_GEN_F01_DEMOGRAPHIC_INDICATORS_COMPACT.xlsx", read_only=True)
    rows = []
    for i, r in enumerate(wb["Medium variant"].iter_rows(values_only=True)):
        if i < 17 or r[10] is None:
            continue
        code = "WLD" if r[2] == "World" else r[5]
        if not code or (r[8] != "Country/Area" and code != "WLD"):
            continue
        num = lambda v: float(v) if isinstance(v, (int, float)) else float("nan")
        rows.append({"code": code, "year": int(r[10]), "population": round(num(r[12]) * 1000), "fertility": num(r[26]),
                     "life_expectancy": num(r[34]), "net_migration_rate": num(r[64])})
    out = pd.DataFrame(rows).sort_values(["code", "year"])
    BENCH.mkdir(exist_ok=True)
    out.to_csv(BENCH / "wpp2024_medium.csv", index=False)
    print(f"WPP 2024 medium variant: {out.code.nunique()} countries and the world, {out.year.min()}-{out.year.max()}")
    return out


def main():
    raw_manifest.check()  # the raw files must be the recorded ones
    ged = pd.read_csv(RAW / "GEDEvent_v26_1.csv", low_memory=False,
                      usecols=["year", "type_of_violence", "country", "country_id", "best", "side_a", "side_b",
                               "gwnoa", "gwnob", "date_end", "latitude", "longitude"])
    e = pd.read_csv(RAW / "EPR-2021.csv")
    gw = gw_map(ged, e)
    cy, pairs = ucdp(ged, gw)
    ep = epr(e, gw)
    wo = weo(pd.read_csv(RAW / "IMF-WEO.csv", low_memory=False))
    wpp = wpp_table_a2()
    wpp_indicators()
    print(f"UCDP: {len(cy)} country-years, {cy.code.nunique()} countries, {cy.year.min()}-{cy.year.max()}; "
          f"{len(pairs)} interstate pair-years")
    print(f"EPR: {len(ep)} country-years, {ep.code.nunique()} countries, to {ep.year.max()}")
    print(f"IMF WEO: {wo.code.nunique()} countries, {wo.year.min()}-{wo.year.max()}")
    print(f"WPP 2024 Table A2: {len(wpp)} rows")


if __name__ == "__main__":
    main()
