"""Every field the world state can hold: its level, unit and meaning.

Modules may only read and write fields listed in a schema, so the schema is the
single source of truth for what the world contains. A module spec that needs a
new field adds it to BASE_FIELDS in the same pull request.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Iterator


class Level(str, Enum):
    GLOBAL = "global"    # one value for the whole world
    COUNTRY = "country"  # one value per country
    GROUP = "group"      # one value per population group in each country
    LINK = "link"        # one value per ordered pair of countries
    AGE = "age"          # one value per country and single year of age, 0 to 100 and over


@dataclass(frozen=True)
class Field:
    name: str
    level: Level
    unit: str
    description: str
    default: float = 0.0


class UnknownField(KeyError):
    pass


class Schema:
    """An ordered, immutable set of fields."""

    def __init__(self, fields: Iterable[Field]):
        self._fields: dict[str, Field] = {}
        for f in fields:
            if f.name in self._fields:
                raise ValueError(f"field defined twice: {f.name}")
            self._fields[f.name] = f

    def __getitem__(self, name: str) -> Field:
        try:
            return self._fields[name]
        except KeyError:
            raise UnknownField(name) from None

    def __contains__(self, name: object) -> bool:
        return name in self._fields

    def __iter__(self) -> Iterator[Field]:
        return iter(self._fields.values())

    def __len__(self) -> int:
        return len(self._fields)

    def names(self) -> list[str]:
        return list(self._fields)

    def extended(self, extra: Iterable[Field]) -> "Schema":
        return Schema([*self, *extra])


C, G, L = Level.COUNTRY, Level.GROUP, Level.LINK
AGES = 101  # single years 0-99, and 100 and over

# Fields filled from the starting dataset (see data.py and prototype/data/sources.json).
BASE_FIELDS = [
    Field("population", C, "people", "Resident population (UN WPP 2024)"),
    Field("population_growth", C, "per year", "Average population growth over the last five years"),
    Field("gdp_pc", C, "2021 international $ PPP", "GDP per person (World Bank WDI)"),
    Field("gdp_pc_growth_recent", C, "per year", "Average growth of income per person over the last ten years"),
    Field("life_expectancy", C, "years", "Period life expectancy at birth (UN WPP 2024)"),
    Field("schooling", C, "years", "Average years of education, population aged 15-64"),
    Field("extreme_poverty", C, "share of population", "Share below $3.00 a day, 2021 PPP (World Bank PIP)"),
    Field("gini", C, "0-1", "Gini index of income or consumption (World Bank PIP)"),
    Field("life_satisfaction", C, "0-10", "Cantril ladder (World Happiness Report)"),
    Field("hdi", C, "0-1", "Human Development Index (UNDP)"),
    Field("civil_liberties", C, "0-1", "V-Dem civil liberties index"),
    Field("participatory_democracy", C, "0-1", "V-Dem participatory democracy index"),
    Field("liberal_democracy", C, "0-1", "V-Dem liberal democracy index"),
    Field("rule_of_law", C, "0-1", "V-Dem rule of law index"),
    Field("political_corruption", C, "0-1", "V-Dem political corruption index (higher is more corrupt)"),
    Field("co2_pc", C, "t CO2 per person per year", "Territorial CO2 emissions (Global Carbon Budget)"),
    Field("low_carbon_share_electricity", C, "share", "Low-carbon share of electricity"),
    Field("low_carbon_share_energy", C, "share", "Low-carbon share of primary energy"),
    Field("military_spending", C, "share of GDP", "Military expenditure (SIPRI)"),
    Field("trade_openness", C, "share of GDP", "Exports plus imports (World Bank WDI)"),
    Field("conflict_death_rate", C, "deaths per 100,000 per year", "Deaths in armed conflict (UCDP)"),
    Field("homicide_rate", C, "per 100,000 per year", "Intentional homicides (UNODC)"),
    Field("group_population", G, "people", "People in each population group", default=float("nan")),
    Field("land_border", L, "0 or 1", "1 if the two countries share a land border"),
]

BASE_SCHEMA = Schema(BASE_FIELDS)
