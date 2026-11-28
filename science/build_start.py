"""Starting values the engine needs beyond the prototype's 2025 cross-section.

    python3 build_start.py      (after build_panel.py)

Writes engine/src/world_engine/library/start-2025.json with, for each of the 195 countries:
- four more V-Dem indices for 2025: polyarchy, physical integrity, freedom of expression, judicial constraints;
- fertility in 2025 and in each of the 25 years before (population growth depends on fertility 25 years ago);
- the last year of civil war in V-Dem (its series ends in 2006), recent coup attempts, and resource income as a
  share of income.
Countries V-Dem does not cover (21 small states) get values predicted from the indices the prototype has for them,
and are flagged as estimated.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

SCIENCE = Path(__file__).resolve().parent
ROOT = SCIENCE.parent
OUT = ROOT / "engine" / "src" / "world_engine" / "library" / "start-2025.json"
INDICES = ["polyarchy", "physical_integrity", "free_expression", "judicial_constraints"]
PROTO_X = {"civ": "civil_liberties", "par": "participatory_democracy", "lib": "liberal_democracy",
           "rol": "rule_of_law", "cor": "political_corruption"}
LAG = 25
HISTORY = list(range(1950, 2026))


WAR_DEATHS = 1000
EXCLUDED = {"POWERLESS", "DISCRIMINATED", "SELF-EXCLUSION"}


def civil_war_history(p: pd.DataFrame, ucdp: pd.DataFrame) -> dict[str, list[int]]:
    """Years of civil war per country: V-Dem to 1988, UCDP from 1989."""
    out: dict[str, list[int]] = {}
    for code, g in p[(p.civil_war == 1) & (p.year < 1989)].groupby("code"):
        out.setdefault(code, []).extend(int(y) for y in g.year)
    u = ucdp[ucdp.state_intra >= WAR_DEATHS].reset_index()
    for code, g in u.groupby("code"):
        out.setdefault(code, []).extend(int(y) for y in g.year)
    return {k: sorted(set(v)) for k, v in out.items()}


def add_conflict(rec, code, ucdp, war_hist):
    row = ucdp.loc[(code, 2025)] if (code, 2025) in ucdp.index else None
    intra = float(row.state_intra) if row is not None else 0.0
    q4 = float(row.intra_deaths_q4) if row is not None else 0.0
    rec["civil_war"] = int(intra >= WAR_DEATHS and q4 >= 25)
    rec["war_deaths_2025"] = intra
    rec["conflict_deaths_2025"] = float(row.total) if row is not None else 0.0
    years = war_hist.get(code, [])
    rec["last_civil_war"] = max(years) if years else None
    run, y = 0, 2025
    while y in years:
        run, y = run + 1, y - 1
    rec["war_years"] = run


def add_groups(rec, code, groups, country, est):
    g = groups[groups.code == code]
    if g.empty:
        rec["groups"], rec["excluded_share"], rec["discriminated_share"] = [], 0.0, 0.0
        est.append("groups_none_in_epr")
        return
    latest = g[g["to"] == g["to"].max()]
    rec["groups"] = [{"name": r.group, "size": round(float(r.size), 4), "status": r.status}
                     for r in latest.sort_values("size", ascending=False).itertuples()]
    c = country[(country.code == code)].sort_values("year").iloc[-1]
    rec["excluded_share"] = round(float(c.excluded_share), 4)
    rec["discriminated_share"] = round(float(c.discriminated_share), 4)
    rec["groups_year"] = int(c.year)


def add_finance(rec, code, weo, est):
    def val(ind, year=2025):
        v = weo[ind].get((code, year), np.nan) if ind in weo else np.nan
        return None if pd.isna(v) else round(float(v), 3)
    for k in ("debt", "revenue", "expenditure", "primary_balance", "overall_balance", "inflation"):
        rec[f"imf_{k}"] = val(k)
    pc = [val("gdp_pc_ppp_const", y) for y in range(2025, 2031)]
    rec["growth_outlook"] = round(float(np.log(pc[-1] / pc[0]) / 5), 4) if all(pc) else None
    infl = [v for v in (val("inflation", y) for y in (2023, 2024, 2025)) if v is not None]
    debt_prev = val("debt", 2024)
    if rec["imf_primary_balance"] is not None and rec["imf_overall_balance"] is not None and debt_prev:
        interest = rec["imf_primary_balance"] - rec["imf_overall_balance"]
        nominal = interest / debt_prev
        rec["real_interest"] = round(float(np.clip(nominal - (np.mean(infl) / 100 if infl else 0.0), -0.05, 0.15)), 4)
    else:
        rec["real_interest"] = None
    if rec["imf_debt"] is None:
        est.append("imf_debt")


def main():
    p = pd.read_csv(SCIENCE / "data" / "panel.csv")
    cs = json.loads((ROOT / "prototype" / "site" / "countries.json").read_text())["countries"]
    proto = pd.DataFrame(cs).set_index("code")
    latest = p[p.year == 2025].set_index("code")
    out, notes = {}, {}

    # predictors for countries without V-Dem
    X = np.column_stack([np.ones(len(proto))] + [proto[k].to_numpy(float) for k in PROTO_X])
    have = proto.index.isin(latest.dropna(subset=INDICES).index)
    coefs = {}
    for c in INDICES:
        y = latest.reindex(proto.index)[c].to_numpy(float)
        b, *_ = np.linalg.lstsq(X[have], y[have], rcond=None)
        coefs[c] = b
        r2 = 1 - np.nanvar(y[have] - X[have] @ b) / np.nanvar(y[have])
        notes[c] = f"predicted from the five prototype V-Dem indices where missing (R squared {r2:.2f})"
    Xf = np.column_stack([np.ones(len(proto)), np.log(proto["gdp"].astype(float)), proto["le"].astype(float)])
    fy = latest.reindex(proto.index).fertility.to_numpy(float)
    okf = ~np.isnan(fy)
    bf, *_ = np.linalg.lstsq(Xf[okf], fy[okf], rcond=None)
    notes["fertility"] = "predicted from income and life expectancy where missing"

    hist = p.set_index(["code", "year"])
    ucdp = pd.read_csv(SCIENCE / "data" / "conflict_ucdp.csv").set_index(["code", "year"])
    war_hist = civil_war_history(p, ucdp)
    epr_groups = pd.read_csv(SCIENCE / "data" / "epr_groups.csv")
    epr_country = pd.read_csv(SCIENCE / "data" / "epr_country.csv")
    weo = pd.read_csv(SCIENCE / "data" / "imf_weo.csv").set_index(["code", "year"])
    pairs = pd.read_csv(SCIENCE / "data" / "interstate_ucdp.csv")
    coups = p[(p.year >= 2022) & (p.year <= 2024)].groupby("code").coup_attempts.sum()
    res = p.dropna(subset=["resource_income_pc", "gdp_pc"]).sort_values("year").groupby("code").tail(1).set_index("code")
    for i, code in enumerate(proto.index):
        rec, est = {}, []
        for c in INDICES:
            v = latest[c].get(code, np.nan) if code in latest.index else np.nan
            if np.isnan(v):
                v, _ = float(np.clip(X[i] @ coefs[c], 0.01, 0.99)), est.append(c)
            rec[c] = round(float(v), 4)
        f = latest.fertility.get(code, np.nan) if code in latest.index else np.nan
        if np.isnan(f):
            f, _ = float(np.clip(Xf[i] @ bf, 1.2, 7.5)), est.append("fertility")
        rec["fertility"] = round(float(f), 3)
        past = []
        for k in range(1, LAG + 1):
            v = hist.fertility.get((code, 2025 - k), np.nan)
            past.append(float(v) if pd.notna(v) else None)
        if any(v is None for v in past):
            last = rec["fertility"]
            filled = []
            for v in past:  # fill gaps with the nearest later value
                last = v if v is not None else last
                filled.append(round(last, 3))
            past = filled
            est.append("fertility_past")
        rec["fertility_past"] = [round(v, 3) for v in past]
        rec["coup_recent"] = int(coups.get(code, 0) > 0)
        if code in res.index and res.at[code, "gdp_pc"] > 0:
            rec["resource_share"] = round(float(min(res.at[code, "resource_income_pc"] / res.at[code, "gdp_pc"], 0.8)), 4)
            rec["resource_year"] = int(res.at[code, "year"])
        else:
            rec["resource_share"] = 0.0
            est.append("resource_share")
        # history for rebuilding today's age structure: fertility and life expectancy 1950-2025, population 1950
        series = {}
        for col, now in (("fertility", rec["fertility"]), ("life_expectancy", float(proto.at[code, "le"]))):
            vals = [hist[col].get((code, y), np.nan) for y in HISTORY]
            known = [v for v in vals if pd.notna(v)]
            if not known:
                vals, _ = [now] * len(HISTORY), est.append(f"{col}_history")
            else:
                first = known[0]
                filled, last = [], first
                for v in vals:  # before the first known year: the first value; gaps: the last known value
                    last = float(v) if pd.notna(v) else last
                    filled.append(round(last, 3))
                vals = filled
            series[col] = vals
        rec["history"] = series
        pop50 = hist.population.get((code, 1950), np.nan)
        rec["population_1950"] = float(pop50) if pd.notna(pop50) else None
        add_conflict(rec, code, ucdp, war_hist)
        add_groups(rec, code, epr_groups, epr_country, est)
        add_finance(rec, code, weo, est)
        rec["est"] = est
        out[code] = rec
    active = pairs[(pairs.year == 2025) & (pairs.deaths >= WAR_DEATHS) & (pairs.deaths_q4 >= 25)]
    interstate = sorted({tuple(sorted((a, b))) for a, b in zip(active.a, active.b)})
    meta = {"version": "start-2025", "source": "science/build_start.py on science/data/ (V-Dem v16, UCDP GED 26.1, "
                                               "EPR 2021, IMF WEO October 2026)",
            "interstate_wars": [list(x) for x in interstate],
            "notes": notes | {"last_civil_war": "Last year of civil war: V-Dem e_civil_war to 1988, UCDP GED 26.1 "
                                                "(1,000 or more state-based battle deaths inside the country) from 1989",
                              "civil_war": "UCDP GED 26.1: 1,000 or more state-based battle deaths in 2025 and still "
                                           "fighting in October-December 2025",
                              "groups": "Ethnic Power Relations 2021: politically relevant groups in the latest year, "
                                        "with population share and access to power",
                              "finance": "IMF World Economic Outlook, October 2026: 2025 values; growth outlook is the "
                                         "IMF projection of income per person, 2025-2030",
                              "interstate_wars": "UCDP GED 26.1: pairs of governments with 1,000 or more battle deaths "
                                                 "in 2025 and fighting in October-December 2025",
                              "coup_recent": "V-Dem coup attempts 2022-2024",
                              "resource_share": "V-Dem resource income per person over Maddison income, latest year with both",
                              "history": "Fertility and life expectancy 1950-2025 (V-Dem external data), gaps filled with "
                                         "the nearest known value; used to rebuild today's age structure"},
            "history_years": [HISTORY[0], HISTORY[-1]],
            "countries": out}
    OUT.write_text(json.dumps(meta, indent=0, sort_keys=True))
    n_est = {k: sum(k in r["est"] for r in out.values()) for k in [*INDICES, "fertility", "fertility_past", "resource_share",
                                                              "fertility_history", "life_expectancy_history"]}
    print(f"wrote {OUT.relative_to(ROOT)}: {len(out)} countries; estimated values: {n_est}")


if __name__ == "__main__":
    main()
