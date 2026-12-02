"""Put the two readers' findings side by side, per country and per sentence.

    python3 research/summaries/merge_readings.py <folder with A/ and B/> research/summaries/results/readings.json

A finding both readers made on the same sentence is "both"; one that only one made is "one", and is the
research session's to settle by opening the text.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()[:60]


def load(p: Path):
    try:
        return json.loads(p.read_text())
    except Exception as e:  # a reader's file that is not valid JSON is reported, not dropped
        return {"_unreadable": str(e)}


def main(folder: Path, out: Path):
    names = sorted({p.stem for r in "AB" for p in (folder / r).glob("*.json")})
    rows = {}
    tot = {"A": 0, "B": 0}
    for n in names:
        a, b = (load(folder / r / f"{n}.json") if (folder / r / f"{n}.json").exists() else None for r in "AB")
        fa = {key(f.get("sentence", "")): f for f in (a or {}).get("findings", [])}
        fb = {key(f.get("sentence", "")): f for f in (b or {}).get("findings", [])}
        tot["A"] += len(fa)
        tot["B"] += len(fb)
        merged = []
        for k in dict.fromkeys(list(fa) + list(fb)):
            who = "both" if k in fa and k in fb else ("A" if k in fa else "B")
            merged.append({"found_by": who, "A": fa.get(k), "B": fb.get(k)})
        rows[n] = {"read_by": [r for r, x in (("A", a), ("B", b)) if x and "_unreadable" not in x],
                   "sentences_checked": {"A": (a or {}).get("sentences_checked"), "B": (b or {}).get("sentences_checked")},
                   "findings": merged, "omissions": {"A": (a or {}).get("omissions", []), "B": (b or {}).get("omissions", [])},
                   "standing": {"A": (a or {}).get("standing"), "B": (b or {}).get("standing")}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    nb = sum(1 for r in rows.values() for f in r["findings"] if f["found_by"] == "both")
    no = sum(1 for r in rows.values() for f in r["findings"] if f["found_by"] != "both")
    full = sum(1 for r in rows.values() if len(r["read_by"]) == 2)
    print(f"{len(rows)} countries, {full} read by both; findings A {tot['A']}, B {tot['B']}; by both {nb}, by one {no}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
