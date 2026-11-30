"""Ideas: policies an AI proposes in its own words.

The engine is meant to receive things nobody has tried. An idea goes through
two steps, and its text never reaches a world module:

1. Known or new. If the idea restates a known block ("introduce a carbon
   tax"), it is refused with a pointer to that block: the government sets the
   block itself, with a number, because words do not carry a direction or a
   size ("abolish the wealth tax" names the wealth tax and means its opposite).
   Version 0 matches words against each block's name and aliases; version 1
   adds a panel of language models that must agree, with its reasoning logged.
2. Reference class. An idea that matches nothing is new. It gets effects on the
   channels its category touches, drawn from that category's own effect sizes
   (reference-class forecasting, Kahneman and Tversky 1977; Flyvbjerg 2008):
   centred on zero, so a new idea is presumed neither good nor bad, with a
   spread as wide as known policies of its kind, on about half of those
   channels. The draw depends on the world
   seed and the idea, so the same idea always does the same thing in the same
   world, and differs between worlds. Ensembles then show what an idea does
   across many possible truths.

Every idea is recorded with its text in the event log, which is the idea
registry: researchers review recurring ideas and may promote them to blocks
with proper evidence.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

import numpy as np

from ..rng import stream
from .catalogue import CATEGORIES, Catalogue

_WORD = re.compile(r"[a-z0-9&']+")
_STOP = frozenset("a an and the of to for in on with by from all every our new more less into at as or be is are "
                  "we will shall must should it its their this that".split())
MATCH_THRESHOLD = 0.5
TOUCH_SHARE = 0.5  # a new idea moves about half the channels its category touches; real reforms are not everywhere at once
CATEGORY_WORDS = {
    "fiscal": "tax taxes levy budget revenue spending deficit debt".split(),
    "economy": "market markets industry trade wages jobs business companies investment growth".split(),
    "social": "poverty welfare health school education pension citizens care".split(),
    "demography": "births children families population migrants migration".split(),
    "energy": "energy carbon climate oil gas coal solar wind emissions".split(),
    "institutions": "assembly parliament vote voting election council court constitution citizens democracy "
                    "referendum lottery sortition transparency accountability".split(),
    "security": "police army security surveillance order protest prison".split(),
    "foreign": "alliance treaty neighbours neighbors foreign border war peace union".split(),
}


def words(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in _STOP]


def idea_key(text: str, category: str) -> int:
    """A 48-bit fingerprint of the idea; exact in a float64 state array."""
    norm = " ".join(words(text)) + "|" + category
    return int.from_bytes(hashlib.sha256(norm.encode()).digest()[:6], "big")


def match_block(text: str, catalogue: Catalogue) -> tuple[str | None, float]:
    """The block an idea most likely restates, with a score from 0 to 1."""
    t = " " + " ".join(_WORD.findall(text.lower())) + " "
    tw = set(words(text))
    best, score = None, 0.0
    for b in catalogue.blocks.values():
        for phrase in (b.name.lower(), *b.aliases):
            pw = words(phrase)
            if not pw:
                continue
            if f" {' '.join(_WORD.findall(phrase))} " in t:
                s = 0.6 + 0.4 * min(1.0, len(pw) / max(1, len(tw)))  # the phrase appears whole
            else:
                s = len(set(pw) & tw) / len(set(pw) | tw) if tw else 0.0
            if s > score:
                best, score = b.id, s
    return (best, score) if score >= MATCH_THRESHOLD else (None, score)


def guess_category(text: str, given: str | None) -> str:
    if given in CATEGORIES:
        return given
    tw = set(words(text))
    counts = {c: len(tw & set(ws)) for c, ws in CATEGORY_WORDS.items()}
    best = max(counts, key=lambda c: (counts[c], -CATEGORIES.index(c)))
    return best if counts[best] else "institutions"


@dataclass(frozen=True)
class ReferenceClass:
    """For one category: the channels its blocks touch, and how large their effects are."""
    category: str
    spread: dict[str, float]  # channel -> typical effect size at full strength
    ramp: float
    capacity: float


def reference_classes(catalogue: Catalogue) -> dict[str, ReferenceClass]:
    out = {}
    for cat in CATEGORIES:
        sizes: dict[str, list[float]] = {}
        ramps, caps = [], []
        for b in catalogue.by_category(cat):
            caps.append(b.capacity)
            for e in b.effects:
                if e.on != "self":
                    continue
                sizes.setdefault(e.channel, []).append(abs(e.central) * b.typical * 2)  # at the block's full range
                ramps.append(e.ramp)
        if sizes:
            out[cat] = ReferenceClass(cat, {ch: float(np.median(v)) for ch, v in sorted(sizes.items())},
                                      float(np.median(ramps)) if ramps else 3.0,
                                      float(np.median(caps)) if caps else 0.5)
    return out


def idea_effects(seed: int, key: int, ref: ReferenceClass) -> dict[str, float]:
    """The effects of a new idea at full strength, in this world. Pure function of seed, idea and class."""
    out = {}
    for ch, size in ref.spread.items():
        g = stream(seed, f"idea:{key}:{ch}")
        touches, value = g.random() < TOUCH_SHARE, g.normal(0.0, size)
        out[ch] = float(value) if touches else 0.0
    return out
