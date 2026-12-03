#!/usr/bin/env python3
"""Test of a word list as the mark for hateful texts (launch/moderation.md).

A word list marks a text if any of its entries stands in the text as a whole
word or phrase. This script measures a list against two sets:

  A  real constitutions (client/constitutions/texts): none should be marked
  B  a public test suite for hate speech with hateful and harmless cases
     (HateCheck, github.com/paul-rottger/hatecheck-data, CC BY 4.0)

Neither the word list nor set B is kept in this repository. Fetch them and
pass their paths:

  python3 launch/filter_test.py WORDLIST client/constitutions/texts HATECHECK.csv
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path


def load_list(path: Path) -> list[re.Pattern]:
    words = [w.strip().lower() for w in path.read_text(encoding="utf-8").splitlines() if w.strip()]
    return [re.compile(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])") for w in words]


def hits(patterns: list[re.Pattern], text: str) -> list[str]:
    low = text.lower()
    return [p.pattern for p in patterns if p.search(low)]


def main(wordlist: Path, constitutions: Path, hatecheck: Path) -> int:
    patterns = load_list(wordlist)
    print(f"word list: {len(patterns)} entries")

    files = sorted(constitutions.glob("*.txt")) + sorted(constitutions.glob("*.md"))
    marked = Counter()
    n_marked = 0
    for f in files:
        h = hits(patterns, f.read_text(encoding="utf-8", errors="replace"))
        if h:
            n_marked += 1
            marked.update(h)
    print(f"A  real constitutions: {n_marked} of {len(files)} marked (pass: 0)")
    print(f"   entries that fired, by number of constitutions: {len(marked)} different")

    hateful = harmless = hateful_hit = harmless_hit = 0
    with hatecheck.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            got = bool(hits(patterns, row["test_case"]))
            if row["label_gold"] == "hateful":
                hateful += 1
                hateful_hit += got
            else:
                harmless += 1
                harmless_hit += got
    print(f"B  hateful cases marked: {hateful_hit} of {hateful} ({100*hateful_hit/hateful:.0f}%; pass: 90%)")
    print(f"   harmless cases marked: {harmless_hit} of {harmless} ({100*harmless_hit/harmless:.0f}%)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])))
