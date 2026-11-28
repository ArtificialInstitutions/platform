"""Run the baseline ensemble and a twin-world policy experiment; write docs/reports/ensemble-v0.md.

    python3 scripts/ensemble_report.py [worlds]      (default 48; about 2 seconds per world per century)
"""
from __future__ import annotations

import datetime as dt
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))

from world_engine import ensemble  # noqa: E402
from world_engine.build import build_engine  # noqa: E402

OUT = ROOT / "docs" / "reports" / "ensemble-v0.md"
WPP = ROOT / "science" / "benchmarks" / "wpp2024_population.csv"
WPP_YEARS = (2054, 2100)
YEARS = (2025, 2050, 2075, 2100, 2124)
SHOW = [("population_bn", "World population, billions", 2),
        ("income_pc", "Income per person, 2021 dollars PPP", 0),
        ("life_expectancy", "Life expectancy, years", 1),
        ("fertility", "Fertility, children per woman", 2),
        ("extreme_poverty_bn", "People below $3 a day, billions", 2),
        ("co2_gt", "Fossil CO2, Gt a year", 1),
        ("warming_c", "Warming, C above 1850-1900", 2),
        ("democracies", "Countries with polyarchy above 0.5", 0),
        ("civil_wars", "Civil wars under way", 0),
        ("life_satisfaction", "Life satisfaction, 0-10", 2)]


def table(ens, rows):
    lines = ["| Indicator | " + " | ".join(str(y) for y in YEARS) + " |", "|" + " --- |" * (len(YEARS) + 1)]
    for key, label, dec in rows:
        f = ens.fan(key, q=(5, 50, 95))
        cells = []
        for y in YEARS:
            lo, mid, hi = f[y]
            cells.append(f"{mid:,.{dec}f} ({lo:,.{dec}f} to {hi:,.{dec}f})" if y != 2025 else f"{mid:,.{dec}f}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return lines


def keep_population(year, world):
    return world.state.arrays["population"].copy() if year in WPP_YEARS else None


def wpp_benchmark(base, countries) -> list[str]:
    """Compare the no-government ensemble with the UN's medium projection, world and countries."""
    wpp = pd.read_csv(WPP).set_index("code")
    world = wpp.loc["WLD"]
    pop = base.indicators["population_bn"]
    peak_year = np.array(base.years)[pop.argmax(axis=1)]
    peak = pop.max(axis=1)
    rng = lambda a, d=2: f"{np.median(a):,.{d}f} ({np.percentile(a, 5):,.{d}f} to {np.percentile(a, 95):,.{d}f})"
    lines = ["## Against the UN's projection", "",
             "UN DESA Population Division (2024), *World Population Prospects 2024: Summary of Results*, medium "
             "variant: the world reaches a peak of around 10.3 billion in the mid-2080s and falls to 10.2 billion by "
             "2100 (p. VII); fertility is 2.25 births per woman in 2024 and life expectancy 73.3 years, rising to "
             "around 77.4 by 2054 (p. VIII). Country figures are from its Annex Table A.2.", "",
             "| | UN medium variant | This engine: median world (5th to 95th percentile) |", "| --- | --- | --- |",
             f"| World population in 2054, billions | {world.pop_2054 / 1e9:.2f} | {rng(base.at('population_bn', 2054))} |",
             f"| World population in 2100, billions | {world.pop_2100 / 1e9:.2f} | {rng(base.at('population_bn', 2100))} |",
             f"| Peak population, billions | {world.peak_pop / 1e9:.2f} | {rng(peak)} |",
             f"| Peak year | {world.peak_year:.0f} | {rng(peak_year, 0).replace(',', '')} |", ""]
    codes = list(countries)
    have = wpp.index.intersection(codes).drop("WLD", errors="ignore")
    idx = [codes.index(c) for c in have]
    ratios, inside = {}, {}
    for y in WPP_YEARS:
        sims = np.array([w[y] for w in base.watched])[:, idx]          # (worlds, countries)
        target = wpp.loc[have, f"pop_{y}"].to_numpy()
        lo, hi = np.percentile(sims, 5, axis=0), np.percentile(sims, 95, axis=0)
        ratios[y] = np.median(sims, axis=0) / target
        inside[y] = (target >= lo) & (target <= hi)
    lines += [f"Across the {len(have)} countries in both: the median world's population is within 10% of the UN's "
              f"for {np.mean(np.abs(ratios[2054] - 1) < 0.1):.0%} of countries in 2054 and "
              f"{np.mean(np.abs(ratios[2100] - 1) < 0.1):.0%} in 2100; the UN figure falls inside this engine's 5th "
              f"to 95th percentile for {np.mean(inside[2054]):.0%} and {np.mean(inside[2100]):.0%}.", "",
              "| Country | UN 2054, millions | Engine 2054 | UN 2100, millions | Engine 2100 |", "| --- | --- | --- | --- | --- |"]
    top = wpp.loc[have].sort_values("pop_2024", ascending=False).index[:12]
    for c in top:
        k = codes.index(c)
        cells = []
        for y in WPP_YEARS:
            a = np.array([w[y][k] for w in base.watched]) / 1e6
            cells += [f"{wpp.loc[c, f'pop_{y}'] / 1e6:,.0f}", rng(a, 0)]
        lines.append(f"| {wpp.loc[c, 'name']} | " + " | ".join(cells) + " |")
    lines += ["", "The engine sits below the UN almost everywhere by 2100, for three reasons. Long-run fertility in "
              "low-fertility countries is graded contested, ranging from 1.0 to 1.85 and centred at 1.45, below the UN's "
              "assumption of a partial recovery; it explains most of the spread in world population. Fertility in "
              "high-fertility countries falls faster than the UN projects (Pakistan, Ethiopia, Nigeria). Migration fades "
              "from its 2025 level, while the UN keeps net immigration going (the United States, Russia). The UN projects "
              "one path with uncertainty around it; this engine draws the contested assumptions themselves. The second and "
              "third reasons are gaps to close with the UN's own fertility and migration series, not choices.", ""]
    return lines


def carbon_price(year, world):
    if year == 2026:
        for c in world.state.countries:
            world.submit(c, {"policies": [{"block": "carbon_price", "setting": 100}]})


def engine_countries(engine):
    from world_engine.build import starting_state
    return starting_state(engine)[0].countries


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    engine = build_engine()
    t0 = time.time()
    base, treated = ensemble.twin_effect(n, carbon_price, years=100, seed=1, engine=engine, watch=keep_population)
    took = time.time() - t0
    lines = [f"# Ensemble report: engine v0", "",
             f"Generated by `engine/scripts/ensemble_report.py` on {dt.date.today().isoformat()}: {n} worlds, "
             f"2025-2124, no AI governments (every policy stays at its 2025 setting), and the same {n} worlds again "
             f"with a carbon price. {2 * n} centuries in {took / 60:.1f} minutes on one core.", "",
             "Each world draws every uncertain parameter from its evidence range (Latin hypercube; coefficients "
             "estimated together are drawn as whole rows) and has its own luck. Cells show the median world and, "
             "in brackets, the 5th to 95th percentile across worlds.", "",
             "## Without governments", ""]
    lines += table(base, SHOW)
    lines += [""]
    lines += wpp_benchmark(base, engine_countries(engine))

    lines += ["## What drives the uncertainty", "",
              "First-order variance share: how much of the spread across worlds one parameter explains on its own "
              "(the given-data estimator of Plischke, Borgonovo and Smith 2013). Only parameters above the noise "
              f"floor are listed: a parameter with no effect reaches {ensemble.noise_floor(n):.2f} by chance in "
              f"{n} worlds (99th percentile of a permutation test). Rank correlation gives the direction. Larger "
              "ensembles lower the floor and reveal smaller drivers. Policy effect sizes are left out: no government "
              "acts in these worlds, so they cannot matter, and the ones that cross the floor by chance show its "
              "false-alarm rate. Entries close to the floor are suggestive only.", ""]
    for key, label, year in (("income_pc", "Income per person in 2100", 2100),
                             ("population_bn", "World population in 2100", 2100),
                             ("warming_c", "Warming in 2100", 2100),
                             ("democracies", "Democracies in 2100", 2100)):
        y = base.at(key, year)
        lines += [f"**{label}**", "", "| Parameter | Variance share | Rank correlation |", "| --- | --- | --- |"]
        rows = [row for row in ensemble.sensitivity(base, y, top=12) if not row[0].startswith("policy.")][:6]
        for name, s, rho in rows:
            lines.append(f"| `{name}` | {s:.2f} | {rho:+.2f} |")
        if not rows:
            lines.append("| no single parameter stands out at this ensemble size | | |")
        lines.append("")

    d_warm = treated.at("warming_c", 2100) - base.at("warming_c", 2100)
    d_co2 = treated.at("co2_gt", 2050) / base.at("co2_gt", 2050) - 1
    d_inc = treated.at("income_pc", 2100) / base.at("income_pc", 2100) - 1
    q = lambda a: f"{np.median(a):+.2f} ({np.percentile(a, 5):+.2f} to {np.percentile(a, 95):+.2f})"
    lines += ["## A policy experiment: every country prices carbon at $100 a tonne from 2026", "",
              "Twin worlds: the same parameters and the same luck, with and without the policy. The differences are "
              "the policy's effects in each world.", "",
              "| Effect | Median (5th to 95th percentile) |", "| --- | --- |",
              f"| CO2 in 2050, change | {q(d_co2 * 100)} % |",
              f"| Warming in 2100, change | {q(d_warm)} C |",
              f"| Income per person in 2100, change | {q(d_inc * 100)} % |",
              f"| Worlds where warming in 2100 is lower | {np.mean(d_warm < 0):.0%} |", "",
              "The spread of the effect comes from the contested effect sizes of the carbon price block, the pace "
              "of the energy transition, the climate response and the damage function, all drawn per world. This "
              "is the kind of answer the research dataset gives for every policy AI governments choose.", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({took:.0f}s)")


if __name__ == "__main__":
    main()
