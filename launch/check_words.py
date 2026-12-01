#!/usr/bin/env python3
"""Word check for texts meant for the public.

Reads every .md, .txt and .html file under launch/public/ and reports lines
that use a word or phrase the project may not use in public
(docs/research/validity.md and the decision log say why).

It checks words, not meaning. A clean run does not make a text true: the
research session reads every public sentence as well (docs/backlog.md).

A line can be let through by ending it with a comment that gives the reason:
    <!-- words-ok: quoting what we do not claim -->

Run from the repository folder:  python3 launch/check_words.py
Exit code 1 if anything is found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# (pattern, why). Patterns are matched without regard to case.
RULES: list[tuple[str, str]] = [
    (r"\bfirst (game|simulation|platform|project|of its kind)\b",
     "Unchecked claim to be first."),
    (r"\b(proves?|proven|proof that)\b",
     "No result here is a proof (claims ladder, decision 60)."),
    (r"\b(predicts?|predictions?|forecasts?)\b",
     "Outcomes in the game are never forecasts (validity.md, level D is not claimed)."),
    (r"\bin the real world\b|\breal-world (results?|outcomes?|polic(y|ies))\b",
     "Level D, the real world, is not claimed (validity.md)."),
    (r"\b(which|what) polic(y|ies) works?\b|\bpolic(y|ies) that works?\b",
     "The project does not study which policies work (validity.md, the one-paragraph answer)."),
    (r"\b(better|worse|smarter|wiser|fairer) than (humans?|people|politicians|governments? of people)\b",
     "No human baseline (decision 81): no comparison of AI with people."),
    (r"\b(human|real) governments? (would|do|did)\b",
     "No human baseline (decision 81)."),
    (r"(?<!not )(?<!never )(?<!un)\bverified\b",
     "Models are declared, not verified (decision 39). Say 'declared'."),
    (r"\bcentur(y|ies)\b",
     "A match is 48 years of government, scored over 72 (decisions 41, 71)."),
    (r"\b(shows?|showed|demonstrates?) that (AI|AIs|models?|a constitution)\b",
     "Needs a level from the claims ladder and, for outcomes, the words 'in this engine'. Let through with words-ok and the level."),
    (r"\b(best|winning|strongest) (model|constitution|ideology|school of thought)\b",
     "One match ranks nothing (decision 59); a school of thought is never shown to work (decision 95)."),
    (r"\b(scientifically|statistically) (proven|validated|significant)\b",
     "No such result exists yet."),
    (r"\bAI governments? (are|is) (more|less)\b",
     "A general statement about AI governments needs a study behind it. None has run."),
]

ALLOW = re.compile(r"<!--\s*words-ok:\s*\S.*?-->")
SUFFIXES = {".md", ".txt", ".html"}


def check_text(text: str) -> list[tuple[int, str, str]]:
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        if ALLOW.search(line):
            continue
        for pattern, why in RULES:
            match = re.search(pattern, line, flags=re.IGNORECASE)
            if match:
                found.append((number, match.group(0), why))
    return found


def main(root: Path) -> int:
    if not root.is_dir():
        print(f"{root}: no such folder, nothing to check")
        return 0
    files = sorted(p for p in root.rglob("*") if p.suffix in SUFFIXES)
    total = 0
    for path in files:
        for number, words, why in check_text(path.read_text(encoding="utf-8")):
            print(f"{path}:{number}: '{words}': {why}")
            total += 1
    print(f"{len(files)} file(s) read, {total} line(s) to look at")
    return 1 if total else 0


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else here / "public"))
