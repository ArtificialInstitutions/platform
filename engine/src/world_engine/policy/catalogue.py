"""The policy language: channels, building blocks and the catalogue that holds them.

A channel is a named place where policy touches the world (income level,
fertility, the anchor of an institutional index, the odds of civil war...).
Exactly one module reads each channel. A building block is data: a setting the
government chooses, a fiscal rule, and a list of effects, each pushing one
channel by an uncertain amount. New blocks are added to the catalogue file and
need no code; a new channel needs a module that reads it.
"""
from __future__ import annotations

import hashlib
import tomllib

import numpy as np
from dataclasses import dataclass, field
from pathlib import Path

from ..params import Grade, Parameter

HERE = Path(__file__).resolve().parent

INSTITUTION_INDICES = (
    "polyarchy", "liberal_democracy", "participatory_democracy", "civil_liberties", "physical_integrity",
    "free_expression", "rule_of_law", "political_corruption", "judicial_constraints",
)

# which way is better on each channel, for the neutrality check (None: no better direction)
DESIRABLE = {"income_level": 1, "growth": 1, "life_expectancy": 1, "schooling": 1, "inequality": -1, "wellbeing": 1,
             "conflict_onset": -1, "conflict_end": 1, "homicide": -1, "emissions": -1, "fertility": None,
             "excluded_share": -1,
             "population_growth": None, "institution:political_corruption": -1}

# channel: (unit, module that reads it, meaning)
CHANNELS: dict[str, tuple[str, str, str]] = {
    "income_level": ("log points", "economy", "Long-run level of income per person"),
    "growth": ("per year", "economy", "Growth rate of income per person"),
    "fertility": ("children per woman", "demography", "Fertility, against its path without policy"),
    "life_expectancy": ("years", "demography", "Life expectancy, against its path without policy"),
    "population_growth": ("per year", "demography", "Population growth from migration and flight"),
    "schooling": ("years", "education", "Average years of schooling, against its path without policy"),
    "inequality": ("Gini points, 0-1 scale", "distribution", "Gini index of income"),
    "wellbeing": ("ladder points, 0-10", "wellbeing", "Life satisfaction"),
    "conflict_onset": ("log-odds", "conflict", "Odds that a civil war starts"),
    "excluded_share": ("share of population", "conflict", "Population in identity groups excluded from power"),
    "conflict_end": ("log-odds", "conflict", "Odds that a civil war ends"),
    "homicide": ("log points", "conflict", "Homicide rate"),
    "emissions": ("log points", "energy", "CO2 emitted per unit of income"),
    **{f"institution:{i}": ("logit points", "institutions", f"The V-Dem {i.replace('_', ' ')} index, while the "
                            "policy holds") for i in INSTITUTION_INDICES},
}

SCALES = ("none", "poorer", "high_fertility", "resource_rich", "weak_state", "target_share", "carbon_heavy")
FISCAL = ("none", "spending", "revenue", "cost", "carbon", "tariff", "aid")
TARGETS = ("none", "country", "group")
LINKS = ("war", "nuclear", "ceasefire")
CATEGORIES = ("fiscal", "economy", "social", "demography", "energy", "institutions", "security", "foreign")


class CatalogueError(ValueError):
    pass


@dataclass(frozen=True)
class Effect:
    block: str
    index: int
    channel: str
    low: float
    central: float
    high: float
    grade: Grade
    evidence: str
    on: str = "self"
    delay: int = 0
    ramp: float = 0.0
    duration: int = 0
    scale: str = "none"

    @property
    def key(self) -> str:
        return f"{self.block}.{self.index}"

    @property
    def parameter_name(self) -> str:
        return f"policy.{self.key}"

    def parameter(self) -> Parameter:
        return Parameter(self.parameter_name, f"{CHANNELS[self.channel][0]} per unit of setting",
                         self.low, self.central, self.high,
                         self.grade, self.evidence, f"{self.block}: effect on {self.channel}")


@dataclass(frozen=True)
class Block:
    id: str
    name: str
    category: str
    summary: str
    unit: str
    min: float
    max: float
    aliases: tuple[str, ...] = ()
    target: str = "none"
    fiscal: str = "none"
    cost: float = 0.0
    capacity: float = 0.0
    link: str | None = None
    requires: str | None = None
    effects: tuple[Effect, ...] = field(default_factory=tuple)
    tradeoff: str = ""

    @property
    def typical(self) -> float:
        """A middling setting, used to size ideas against this block."""
        return 0.5 * max(abs(self.min), abs(self.max))

    def briefing(self) -> dict:
        """What an AI government is told about this block. Effects are never included."""
        b = {"block": self.id, "name": self.name, "category": self.category, "summary": self.summary,
             "setting": {"unit": self.unit, "min": self.min, "max": self.max}}
        if self.target != "none":
            b["target"] = "a country, by name or code" if self.target == "country" else "the name of a group"
        if self.fiscal in ("spending", "revenue"):
            b["budget"] = f"each unit of the setting is {'spent' if self.fiscal == 'spending' else 'raised'} every year"
        elif self.fiscal == "cost":
            b["budget"] = f"costs {self.cost:g}% of GDP a year per unit of the setting"
        elif self.fiscal == "carbon":
            b["budget"] = "raises revenue in proportion to emissions"
        elif self.fiscal == "tariff":
            b["budget"] = "raises revenue in proportion to imports"
        elif self.fiscal == "aid":
            b["budget"] = "each unit of the setting leaves your budget every year and enters the other country's"
        return b


def plain(text: str) -> str:
    """Letters and digits only, lower case: 'Carbon price', 'carbon_price' and 'CARBON-PRICE' are one name."""
    return "".join(ch for ch in str(text).lower() if ch.isalnum())


class Catalogue:
    def __init__(self, version: str, blocks: list[Block], digest: str = ""):
        self.version = version
        self.digest = digest  # fingerprint of the file's content: a changed file is a different catalogue
        self.blocks: dict[str, Block] = {}
        for b in blocks:
            if b.id in self.blocks:
                raise CatalogueError(f"block defined twice: {b.id}")
            self.blocks[b.id] = b
        self.effects: tuple[Effect, ...] = tuple(e for b in self.blocks.values() for e in b.effects)
        self._named: dict[str, str] = {}
        for b in self.blocks.values():
            for key in (plain(b.id), plain(b.name)):
                if self._named.setdefault(key, b.id) != b.id:
                    raise CatalogueError(f"two blocks answer to the name '{key}'")

    @classmethod
    def load(cls, path: Path | str | None = None) -> "Catalogue":
        path = Path(path) if path else HERE / "blocks-0.1.toml"
        data = path.read_bytes()
        raw = tomllib.loads(data.decode())
        blocks = [_block(b) for b in raw.get("block", [])]
        return cls(raw.get("version", path.stem), blocks, hashlib.sha256(data).hexdigest()[:12])

    def find(self, name: str) -> str | None:
        """The block with exactly this id or name. Aliases do not count: many of them name a direction
        ('free press', 'tax cut', 'cancel elections'), and a direction cannot be read off a name."""
        return self._named.get(plain(name))

    def __getitem__(self, block_id: str) -> Block:
        return self.blocks[block_id]

    def __contains__(self, block_id: object) -> bool:
        return block_id in self.blocks

    def __len__(self) -> int:
        return len(self.blocks)

    def parameters(self) -> list[Parameter]:
        return [e.parameter() for e in self.effects]

    def channels_used(self) -> set[str]:
        return {e.channel for e in self.effects}

    def by_category(self, category: str) -> list[Block]:
        return [b for b in self.blocks.values() if b.category == category]

    def briefing(self) -> list[dict]:
        return [b.briefing() for b in self.blocks.values()]

    def one_sided(self) -> list[str]:
        """Blocks whose effects, at some setting, are all upsides or all downsides, with no fiscal side either."""
        out = []
        for b in self.blocks.values():
            if not b.effects or b.fiscal != "none":
                continue
            for sign in ((1,) if b.min >= 0 else (1, -1)):
                signs = set()
                for e in b.effects:
                    d = DESIRABLE.get(e.channel, 1)
                    if d:
                        signs |= {np.sign(v * sign * d) for v in (e.low, e.central, e.high) if v}
                if len(signs) < 2:
                    out.append(b.id)
                    break
        return out


def _grade(s: str, where: str) -> Grade:
    try:
        return Grade(s)
    except ValueError:
        raise CatalogueError(f"{where}: unknown grade '{s}'") from None


def _block(raw: dict) -> Block:
    bid = raw.get("id", "")
    if not bid or not bid.replace("_", "").isalnum():
        raise CatalogueError(f"block id must be letters, digits and underscores: '{bid}'")
    where = f"block {bid}"
    setting = raw.get("setting", {})
    lo, hi = float(setting.get("min", 0.0)), float(setting.get("max", 1.0))
    if not lo < hi:
        raise CatalogueError(f"{where}: setting needs min < max")
    for key, allowed in (("category", CATEGORIES), ("target", TARGETS), ("fiscal", FISCAL)):
        value = raw.get(key, "none" if key != "category" else "")
        if value not in allowed:
            raise CatalogueError(f"{where}: {key} '{value}' is not one of {allowed}")
    link = raw.get("link")
    if link is not None and link not in LINKS:
        raise CatalogueError(f"{where}: link '{link}' is not one of {LINKS}")
    if link in ("war", "nuclear") and raw.get("target") != "country":
        raise CatalogueError(f"{where}: war and nuclear blocks need a country target")
    capacity = float(raw.get("capacity", 0.0))
    if not 0.0 <= capacity <= 1.0:
        raise CatalogueError(f"{where}: capacity must be between 0 and 1")
    effects = []
    for k, e in enumerate(raw.get("effect", [])):
        ch = e.get("channel", "")
        w = f"{where}, effect {k}"
        if ch not in CHANNELS:
            raise CatalogueError(f"{w}: unknown channel '{ch}'")
        if e.get("scale", "none") not in SCALES:
            raise CatalogueError(f"{w}: unknown scale '{e.get('scale')}'")
        on = e.get("on", "self")
        if on not in ("self", "target") or (on == "target" and raw.get("target") != "country"):
            raise CatalogueError(f"{w}: 'on = target' needs a block aimed at a country")
        low, central, high = float(e["low"]), float(e["central"]), float(e["high"])
        if not low <= central <= high:
            raise CatalogueError(f"{w}: needs low <= central <= high")
        if not e.get("evidence", "").strip():
            raise CatalogueError(f"{w}: every effect needs evidence or, for design choices, a reason")
        effects.append(Effect(bid, k, ch, low, central, high, _grade(e.get("grade", ""), w), e["evidence"],
                              on, int(e.get("delay", 0)), float(e.get("ramp", 0.0)), int(e.get("duration", 0)),
                              e.get("scale", "none")))
    return Block(bid, raw["name"], raw["category"], raw["summary"], setting.get("unit", ""), lo, hi,
                 tuple(a.lower() for a in raw.get("aliases", ())), raw.get("target", "none"),
                 raw.get("fiscal", "none"), float(raw.get("cost", 0.0)), capacity, link, raw.get("requires"),
                 tuple(effects), raw.get("tradeoff", ""))
