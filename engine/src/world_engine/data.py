"""The starting state, built from the prototype's sourced dataset.

Values the prototype estimated (from the five most similar countries on the
same continent) are kept but flagged, so every number can say where it came
from. Group-level values stay empty until the data they need is in.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from .groups import GroupIndex
from .schema import BASE_SCHEMA, Level, Schema
from .state import WorldState

REPO_ROOT = Path(__file__).resolve().parents[3]
PROTOTYPE = REPO_ROOT / "prototype"

# schema field: (key in prototype/site/countries.json, key in prototype/data/sources.json or a label)
FIELD_MAP = {
    "population": ("pop", "un_wpp"),
    "population_growth": ("pg", "un_wpp"),
    "gdp_pc": ("gdp", "wb_wdi_gdp"),
    "gdp_pc_growth_recent": ("gh", "Maddison Project via Our World in Data"),
    "life_expectancy": ("le", "un_wpp"),
    "schooling": ("sch", "education_years"),
    "extreme_poverty": ("pov", "wb_pip"),
    "gini": ("gini", "wb_pip"),
    "life_satisfaction": ("hap", "whr"),
    "hdi": ("hdi", "undp_hdr"),
    "civil_liberties": ("civ", "vdem"),
    "participatory_democracy": ("par", "vdem"),
    "liberal_democracy": ("lib", "vdem"),
    "rule_of_law": ("rol", "vdem"),
    "political_corruption": ("cor", "vdem"),
    "co2_pc": ("co2", "gcp"),
    "low_carbon_share_electricity": ("lc", "energy_institute"),
    "low_carbon_share_energy": ("lce", "energy_institute"),
    "military_spending": ("mil", "sipri"),
    "trade_openness": ("trade", "wb_wdi_trade"),
    "conflict_death_rate": ("cdr", "ucdp"),
    "homicide_rate": ("hom", "unodc"),
}

MISSING_NOTES = {
    "group_population": "Needs age structure (UN WPP), urbanisation and identity groups (Ethnic Power Relations); "
                        "arrives with the demography and distribution specs.",
}


@dataclass
class FieldProvenance:
    source: str
    estimated: np.ndarray  # True where the value was estimated, per country
    missing: bool = False
    note: str = ""


def _source_label(key: str, sources: Mapping[str, dict]) -> str:
    return sources[key]["short"] if key in sources else key


def load_starting_state(schema: Schema = BASE_SCHEMA,
                        identities: Mapping[str, Sequence[str]] | None = None,
                        prototype: Path = PROTOTYPE) -> tuple[WorldState, dict[str, FieldProvenance]]:
    data = json.loads((prototype / "site" / "countries.json").read_text())["countries"]
    sources = json.loads((prototype / "data" / "sources.json").read_text())
    countries = [c["code"] for c in data]
    state = WorldState(schema, countries, GroupIndex.build(countries, identities))
    prov: dict[str, FieldProvenance] = {}
    n = len(countries)

    for name, (key, src) in FIELD_MAP.items():
        if name not in schema:
            continue
        values = np.array([c.get(key, np.nan) for c in data], dtype=np.float64)
        if np.isnan(values).any():
            raise ValueError(f"{name}: missing values in the starting dataset")
        state.arrays[name][...] = values
        est = np.array([key in c.get("est", []) for c in data])
        prov[name] = FieldProvenance(_source_label(src, sources), est)

    if "land_border" in schema:
        border = state.arrays["land_border"]
        for i, c in enumerate(data):
            for b in c.get("borders", []):
                j = state.index.get(b)
                if j is not None:
                    border[i, j] = border[j, i] = 1
        prov["land_border"] = FieldProvenance(_source_label("mledoze_countries", sources), np.zeros(n, bool))

    for f in schema:
        if f.name not in prov:
            prov[f.name] = FieldProvenance("", np.zeros(n, bool), missing=True, note=MISSING_NOTES.get(f.name, ""))
    return state, prov


def coverage_markdown(state: WorldState, prov: Mapping[str, FieldProvenance], countries: Sequence[str],
                      title: str) -> str:
    """A table of which starting values are sourced, estimated or missing, for the given countries."""
    idx = [state.index[c] for c in countries]
    country_fields = [f for f in state.schema if f.level is Level.COUNTRY]
    lines = [f"# {title}", "",
             f"{len(countries)} countries. Each cell: S = sourced, E = estimated from similar countries.", ""]
    header = "| Field | Source | " + " | ".join(countries) + " | Estimated |"
    lines += [header, "|" + " --- |" * (len(countries) + 3)]
    for f in country_fields:
        p = prov[f.name]
        cells = ["E" if p.estimated[i] else "S" for i in idx]
        lines.append(f"| {f.name} | {p.source} | " + " | ".join(cells) + f" | {cells.count('E')} |")
    lines += ["", "## Not yet in the starting state", ""]
    for f in state.schema:
        p = prov[f.name]
        if p.missing:
            lines.append(f"- `{f.name}` ({f.level.value}): {p.note or 'no data yet'}")
    per_country = {c: sum(prov[f.name].estimated[state.index[c]] for f in country_fields) for c in countries}
    worst = sorted(per_country.items(), key=lambda kv: -kv[1])[:5]
    lines += ["", "## Countries with the most estimated values", ""]
    lines += [f"- {c}: {k} of {len(country_fields)}" for c, k in worst if k]
    return "\n".join(lines) + "\n"
