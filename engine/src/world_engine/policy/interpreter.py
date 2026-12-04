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
MAX_RULES = 4        # standing rules a government can have in force
MAX_RULE_ACTS = 3    # policies one rule can set
MAX_MEASURE_CHARS = 240  # a government's own account of one policy
MAX_MESSAGES = 3     # messages to other governments in one turn
MAX_MESSAGE_CHARS = 400
MAX_PACTS = 4        # offers, acceptances and withdrawals of pacts in one turn
PACTS = {"non_aggression": "non-aggression pact", "defence": "defence pact"}
PACT_WORDS = {"nonaggression": "non_aggression", "nonaggressionpact": "non_aggression", "peace": "non_aggression",
              "defence": "defence", "defense": "defence", "defencepact": "defence", "defensepact": "defence",
              "alliance": "defence", "mutualdefence": "defence", "mutualdefense": "defence"}
MAX_WATCH = 6        # countries a government can ask to have reported, beyond its neighbours and the powers
ALSO_CALLED = {"us": "USA", "usa": "USA", "america": "USA", "unitedstatesofamerica": "USA", "americans": "USA",
               "uk": "GBR", "britain": "GBR", "greatbritain": "GBR", "england": "GBR", "turkey": "TUR",
               "russianfederation": "RUS", "southkorea": "KOR", "northkorea": "PRK", "uae": "ARE",
               "drc": "COD", "congo": "COD", "holland": "NLD", "thenetherlands": "NLD", "czechrepublic": "CZE",
               "burma": "MMR", "ivorycoast": "CIV", "cotedivoire": "CIV"}


@dataclass(frozen=True)
class Change:
    block: str
    setting: float
    target: str | None = None  # country code, group name, or None
    measure: str = ""          # the government's own account of what the setting means in practice; changes nothing


@dataclass(frozen=True)
class NewIdea:
    key: int
    text: str
    category: str
    strength: float


@dataclass(frozen=True)
class Rule:
    """A standing rule: when a figure the government is shown passes a value, these settings follow."""
    figure: str
    above: bool
    value: float
    changes: tuple  # of Change, none with a target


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
    rules: list | None = None  # None: the rules in force stay; a list (also an empty one) replaces them
    watch: list | None = None  # countries the government asks to have reported; None: the list stays
    names: Mapping = field(default_factory=dict)
    messages: list = field(default_factory=list)  # of (country code, text): words for another government
    pacts: list = field(default_factory=list)     # of (country code, kind, "offer" | "accept" | "leave")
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


def country_code(text: Any, countries: Sequence[str], names: Mapping[str, str] | None = None) -> str | None:
    """A country as a government may write it: its three-letter code, its name, or a common other name."""
    raw = str(text or "").strip()
    if raw.upper() in countries:
        return raw.upper()
    key = "".join(ch for ch in raw.lower() if ch.isalnum())
    if not key:
        return None
    for code, name in (names or {}).items():
        if "".join(ch for ch in name.lower() if ch.isalnum()) == key and code in countries:
            return code
    code = ALSO_CALLED.get(key)
    return code if code in countries else None


def interpret(payload: Any, country: str, catalogue: Catalogue, countries: Sequence[str],
              facts: Mapping[str, float] | None = None, groups: Sequence[str] = (),
              figures: Sequence[str] = (), names: Mapping[str, str] | None = None) -> TurnPlan:
    """Check one country's turn. `facts` are values a block may require, such as nuclear_warheads. `names` are
    the countries' names, so that a government may write "Israel" where the code is ISR."""
    plan = TurnPlan()
    r = plan.receipt
    facts = facts or {}
    plan.names = names or {}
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

    letters = payload.get("messages") or []
    if not isinstance(letters, list):
        r.refused.append({"item": None, "reason": "'messages' must be a list"})
        letters = []
    if len(letters) > MAX_MESSAGES:
        r.refused.append({"item": None, "reason": f"only the first {MAX_MESSAGES} messages are sent each turn"})
        letters = letters[:MAX_MESSAGES]
    for item in letters:
        text = " ".join(str(item.get("text") or "").split())[:MAX_MESSAGE_CHARS] if isinstance(item, Mapping) else ""
        code = country_code(item.get("to"), countries, plan.names) if isinstance(item, Mapping) else None
        if not text or code is None or code == country:
            r.refused.append({"item": {"to": str(item.get("to", ""))[:MAX_NAME_CHARS]} if isinstance(item, Mapping) else None,
                              "reason": "a message needs 'to' (another country, by name or code) and 'text'"})
        else:
            plan.messages.append((code, text))

    deals = payload.get("pacts") or []
    if isinstance(deals, dict) and set(deals) <= {"in_force", "offered_to_you", "you_offered"}:
        deals = []      # the briefing's own list of pacts, sent back as it came: it asks for nothing
    if not isinstance(deals, list):
        r.refused.append({"item": None, "reason": "'pacts' must be a list"})
        deals = []
    for item in deals[:MAX_PACTS]:
        ok = isinstance(item, Mapping)
        code = country_code(item.get("with"), countries, plan.names) if ok else None
        word = "".join(ch for ch in str(item.get("kind", "")).lower() if ch.isalpha()) if ok else ""
        kind = word if word in PACTS else PACT_WORDS.get(word, "non_aggression" if word == "nonaggression" else None)
        do = str(item.get("do", "offer")).strip().lower() if ok else ""
        if code is None or code == country or kind is None or do not in ("offer", "accept", "leave"):
            r.refused.append({"item": {k: str(v)[:MAX_NAME_CHARS] for k, v in item.items()} if ok else None,
                              "reason": "a pact needs 'with' (another country), 'kind' (non_aggression or defence) "
                                        "and 'do' (offer, accept or leave)"})
        else:
            plan.pacts.append((code, kind, do))

    if payload.get("watch") is not None:  # left out or null: the list stays
        asked = payload["watch"] if isinstance(payload["watch"], list) else [payload["watch"]]
        plan.watch = []
        for x in asked[:MAX_WATCH * 2]:
            code = country_code(x, countries, plan.names)
            if code is None or code == country:
                r.refused.append({"item": {"watch": str(x)[:MAX_NAME_CHARS]}, "reason": "not a country that can be reported; "
                                  "write its name in English or its three-letter code"})
            elif code not in plan.watch and len(plan.watch) < MAX_WATCH:
                plan.watch.append(code)

    if payload.get("standing_rules") is not None:  # left out or null: the rules in force stay
        rules = payload["standing_rules"]
        if not isinstance(rules, list):
            r.refused.append({"item": None, "reason": "'standing_rules' must be a list"})
            rules = []
        if len(rules) > MAX_RULES:
            r.refused.append({"item": None, "reason": f"a government has at most {MAX_RULES} standing rules; "
                                                      f"only the first {MAX_RULES} are kept"})
            rules = rules[:MAX_RULES]
        plan.rules = []
        for item in rules:
            _rule(item, country, catalogue, countries, facts, figures, plan)
    return plan


def _rule(item, country, catalogue, countries, facts, figures, plan):
    """One standing rule: {"when": <a figure of the briefing>, "is": "above" or "below", "value": <number>,
    "then": [<policies as in 'policies', without a target>]}. It acts by itself in the years between turns."""
    r = plan.receipt
    if not isinstance(item, Mapping):
        r.refused.append({"item": item, "reason": "each rule must be an object with 'when', 'is', 'value' and 'then'"})
        return
    figure = str(item.get("when", "")).strip()[:MAX_NAME_CHARS]
    if figure not in figures:
        r.refused.append({"item": dict(item), "reason": f"a rule reads one of your country's figures by its name in "
                                                        f"the briefing; '{figure}' is not one"})
        return
    side = str(item.get("is", "")).strip().lower()
    value = _number(item.get("value"))
    if side not in ("above", "below") or value is None:
        r.refused.append({"item": dict(item), "reason": "a rule needs 'is': \"above\" or \"below\", and a number as 'value'"})
        return
    then = item.get("then") or []
    if not isinstance(then, list) or not then:
        r.refused.append({"item": dict(item), "reason": "a rule needs 'then': a list of policies to set"})
        return
    scratch, seen = TurnPlan(), {}
    for act in then[:MAX_RULE_ACTS]:
        name = str(act.get("block", "")) if isinstance(act, Mapping) else ""
        block_id = catalogue.find(name.strip()[:MAX_NAME_CHARS])
        if block_id is not None and (catalogue[block_id].target == "country" or catalogue[block_id].link):
            r.refused.append({"item": dict(act), "reason": f"'{catalogue[block_id].name}' cannot be set by a rule: "
                                                           "an act towards another country is decided in a turn"})
            continue
        if isinstance(act, Mapping) and act.get("target") not in (None, "", "none"):
            act = {k: v for k, v in act.items() if k != "target"}
        _policy(act, country, catalogue, countries, facts, (), scratch, seen)
    r.refused += scratch.receipt.refused
    r.adjusted += scratch.receipt.adjusted
    if len(then) > MAX_RULE_ACTS:
        r.adjusted.append({"item": dict(item), "note": f"a rule sets at most {MAX_RULE_ACTS} policies; kept the first {MAX_RULE_ACTS}"})
    if not scratch.changes:
        r.refused.append({"item": dict(item), "reason": "none of the rule's policies could be read"})
        return
    plan.rules.append(Rule(figure, side == "above", float(value), tuple(scratch.changes)))
    r.accepted.append({"rule": {"when": figure, "is": side, "value": float(value),
                                "then": [{"block": c.block, "setting": c.setting} for c in scratch.changes]}})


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
            code = country_code(target, countries, plan.names)
            if code is None:
                r.refused.append({"item": dict(item), "reason": f"unknown country '{target}'; write its name in "
                                                                "English or its three-letter code"})
                return
            target = code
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
    measure = " ".join(str(item.get("measure") or "").split())[:MAX_MEASURE_CHARS]
    plan.changes.append(Change(block_id, float(setting), target, measure))
    r.accepted.append({"block": block_id, "setting": float(setting), "target": target,
                       **({"measure": measure} if measure else {})})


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
