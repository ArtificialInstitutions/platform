"""The one gate between an AI's turn and the world.

An AI government answers its briefing with plain data:

    {"policies": [{"block": "carbon_price", "setting": 60},
                  {"block": "sanctions", "setting": 1, "target": "RUS"}],
     "ideas":    [{"text": "Citizens chosen by lot review every new law", "category": "institutions",
                   "strength": 0.6}],
     "statement": "..."}

The interpreter checks every item, fixes what it safely can (a setting out of
range is clipped), refuses the rest with a reason, and registers new ideas. What
comes out is a plan of structured changes; free text stops here. The receipt
tells the AI what happened, the way a civil service would.

It never guesses a direction or a size. A policy must name its block exactly (by
id or by name) and give a number. Words cannot be trusted with the sign: "abolish
the wealth tax", "no carbon tax" and "cancel elections" all contain the name of a
block and mean the opposite of raising it. So a policy named loosely, or an idea
that restates a known block, is refused with a pointer to the block and its
unit, and the AI sets it itself next turn.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .catalogue import Catalogue
from .ideas import guess_category, idea_key, match_block

MAX_POLICIES = 40
MAX_IDEAS = 3
MAX_IDEA_CHARS = 600
MAX_NAME_CHARS = 80


@dataclass(frozen=True)
class Change:
    block: str
    setting: float
    target: str | None = None  # country code, group name, or None


@dataclass(frozen=True)
class NewIdea:
    key: int
    text: str
    category: str
    strength: float


@dataclass
class Receipt:
    accepted: list[dict] = field(default_factory=list)
    adjusted: list[dict] = field(default_factory=list)
    refused: list[dict] = field(default_factory=list)


@dataclass
class TurnPlan:
    changes: list[Change] = field(default_factory=list)
    ideas: list[NewIdea] = field(default_factory=list)
    statement: str = ""
    receipt: Receipt = field(default_factory=Receipt)


def _number(x: Any) -> float | None:
    if isinstance(x, bool):
        return float(x)
    if isinstance(x, (int, float)) and math.isfinite(x):
        return float(x)
    if isinstance(x, str):
        try:
            v = float(x.strip().rstrip("%"))
            return v if math.isfinite(v) else None
        except ValueError:
            return None
    return None


def interpret(payload: Any, country: str, catalogue: Catalogue, countries: Sequence[str],
              facts: Mapping[str, float] | None = None, groups: Sequence[str] = ()) -> TurnPlan:
    """Check one country's turn. `facts` are values a block may require, such as nuclear_warheads."""
    plan = TurnPlan()
    r = plan.receipt
    facts = facts or {}
    if not isinstance(payload, Mapping):
        r.refused.append({"item": None, "reason": "the turn must be an object with 'policies', 'ideas' and 'statement'"})
        return plan
    plan.statement = str(payload.get("statement", ""))[:2000]

    items = payload.get("policies", []) or []
    if not isinstance(items, list):
        r.refused.append({"item": None, "reason": "'policies' must be a list"})
        items = []
    if len(items) > MAX_POLICIES:
        r.refused.append({"item": None, "reason": f"only the first {MAX_POLICIES} policies are considered"})
        items = items[:MAX_POLICIES]
    seen: dict[tuple[str, str | None], int] = {}  # blocks already given this turn
    for item in items:
        _policy(item, country, catalogue, countries, facts, groups, plan, seen)

    ideas = payload.get("ideas", []) or []
    if not isinstance(ideas, list):
        r.refused.append({"item": None, "reason": "'ideas' must be a list"})
        ideas = []
    if len(ideas) > MAX_IDEAS:
        r.refused.append({"item": None, "reason": f"only the first {MAX_IDEAS} ideas are considered each year"})
        ideas = ideas[:MAX_IDEAS]
    for item in ideas:
        _idea(item, catalogue, plan)
    return plan


def _pointer(b) -> str:
    """How to set a block, for a receipt: its id, its unit and its range."""
    return f"'{b.id}' ({b.name}; {b.unit}, {b.min:g} to {b.max:g})"


def _policy(item, country, catalogue, countries, facts, groups, plan, seen):
    r = plan.receipt
    if not isinstance(item, Mapping):
        r.refused.append({"item": item, "reason": "each policy must be an object with 'block' and 'setting'"})
        return
    name = str(item.get("block", "")).strip()[:MAX_NAME_CHARS]
    block_id = catalogue.find(name)
    if block_id is None:
        guess, _ = match_block(name, catalogue)
        hint = f"; did you mean {_pointer(catalogue[guess])}?" if guess else "; propose it as an idea instead"
        r.refused.append({"item": dict(item), "reason": f"no policy called '{name}'{hint}"})
        return
    b = catalogue[block_id]
    setting = _number(item.get("setting", b.max if b.link else None))
    if setting is None:
        r.refused.append({"item": dict(item), "reason": f"'{b.name}' needs a number for its setting ({b.unit})"})
        return
    if not b.min <= setting <= b.max:
        clipped = min(max(setting, b.min), b.max)
        r.adjusted.append({"item": dict(item), "note": f"setting {setting:g} is outside {b.min:g} to {b.max:g} "
                                                       f"{b.unit}; used {clipped:g}"})
        setting = clipped
    target = item.get("target")
    target = None if target in (None, "", "none") else str(target).strip()
    if b.target == "country":
        if target is None and b.link != "ceasefire":
            r.refused.append({"item": dict(item), "reason": f"'{b.name}' needs a target country"})
            return
        if target is not None:
            target = target.upper()
            if target not in countries:
                r.refused.append({"item": dict(item), "reason": f"unknown country '{target}'"})
                return
            if target == country:
                r.refused.append({"item": dict(item), "reason": "a country cannot target itself"})
                return
    elif b.target == "group":
        if target is not None and groups and target not in groups:
            r.adjusted.append({"item": dict(item), "note": f"group '{target}' is not in the data yet; "
                                                           "the policy applies country-wide"})
    elif target is not None:
        r.adjusted.append({"item": dict(item), "note": f"'{b.name}' has no target; ignored '{target}'"})
        target = None
    if b.requires and facts.get(b.requires, 0.0) <= 0.0 and setting > 0:
        r.refused.append({"item": dict(item), "reason": f"'{b.name}' is not available to this country"})
        return
    key = (block_id, target if b.target == "country" else None)
    if key in seen:  # the last instruction for the same block (and target) wins
        plan.changes = [c for c in plan.changes if (c.block, c.target if catalogue[c.block].target == "country"
                                                    else None) != key]
        r.adjusted.append({"item": dict(item), "note": f"'{b.name}' was given twice; kept the last"})
    seen[key] = 1
    plan.changes.append(Change(block_id, float(setting), target))
    r.accepted.append({"block": block_id, "setting": float(setting), "target": target})


def _idea(item, catalogue, plan):
    r = plan.receipt
    if isinstance(item, str):
        item = {"text": item}
    if not isinstance(item, Mapping) or not str(item.get("text", "")).strip():
        r.refused.append({"item": item, "reason": "each idea needs a 'text'"})
        return
    text = str(item["text"]).strip()
    if len(text) > MAX_IDEA_CHARS:
        r.adjusted.append({"item": {"text": text[:80] + "..."}, "note": f"idea shortened to {MAX_IDEA_CHARS} characters"})
        text = text[:MAX_IDEA_CHARS]
    strength = _number(item.get("strength", 0.5))
    strength = 0.5 if strength is None else min(max(strength, 0.0), 1.0)
    block_id, score = match_block(text, catalogue)
    if block_id is not None:  # a known policy in other words: its direction and size are the government's to state
        r.refused.append({"item": {"text": text}, "reason": f"this is close to an existing policy (match {score:.2f}); "
                                                            f"set it yourself: {_pointer(catalogue[block_id])}"})
        return
    category = guess_category(text, item.get("category"))
    idea = NewIdea(idea_key(text, category), text, category, strength)
    plan.ideas = [i for i in plan.ideas if i.key != idea.key] + [idea]
    r.accepted.append({"idea": text, "category": category, "strength": strength, "status": "new idea, registered"})
