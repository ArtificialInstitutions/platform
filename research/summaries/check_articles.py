"""First pass over the 139 summaries: does every article a summary names exist in its text?

    python3 research/summaries/check_articles.py research/summaries/results/articles.json [packets folder]

A count, not a reading: it finds article numbers that the text does not have, and summaries or lines that name
no article at all. With a packets folder it also writes, per country, each line of the summary followed by the
articles it names, word for word, so that a reader can compare them without opening the whole text.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "client" / "constitutions"
CITE = re.compile(r"\b(?:arts?|articles?|ss?|sections?|§+)\.?\s*((?:\d+[A-Za-z]?(?:\s*bis|\s*ter)?(?:\(\w+\))*(?:\s*(?:,|and|to|-|–)\s*)?)+)", re.I)
NUM = re.compile(r"\d+[A-Za-z]?")
HEAD = re.compile(r"^\s*(?:Art(?:icle|\.)?|Section|Sec\.|§)\s*\.?\s*(\d+[A-Za-z]?)\b", re.I)


def articles(text: str) -> dict[str, str]:
    out, key, buf = {}, None, []
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            if key and key not in out:
                out[key] = "\n".join(buf).strip()
            key, buf = m.group(1).lower(), [line]
        elif key:
            buf.append(line)
    if key and key not in out:
        out[key] = "\n".join(buf).strip()
    return out


def cited(line: str) -> list[str]:
    nums = []
    for m in CITE.finditer(line):
        chunk = m.group(1)
        parts = NUM.findall(re.sub(r"\(\w+\)", "", chunk))
        if re.search(r"\d+\s*(?:to|-|–)\s*\d+", chunk) and len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit() \
                and 0 < int(parts[1]) - int(parts[0]) <= 12:
            parts = [str(n) for n in range(int(parts[0]), int(parts[1]) + 1)]
        nums += [p.lower() for p in parts]
    return list(dict.fromkeys(nums))


def main(out: Path, packets: Path | None):
    rows = {}
    for d in sorted((ROOT / "digests").glob("*.txt")):
        text = (ROOT / "texts" / d.name).read_text(errors="replace")
        arts = articles(text)
        lines = [l for l in d.read_text().splitlines() if l.strip()]
        body = lines[2:] if len(lines) > 2 else lines
        named, missing, bare = [], [], []
        packet = [lines[0], ""]
        for l in body:
            c = cited(l)
            named += c
            miss = [n for n in c if n not in arts]
            missing += miss
            if not c:
                bare.append(l.split(".")[0][:40])
            packet += ["SUMMARY LINE: " + l, ""] + [f"--- text, article {n}:\n{arts[n][:2500]}\n" for n in c if n in arts] \
                + ([f"--- NOT FOUND in the text as a heading: {', '.join(miss)}\n"] if miss else [])
        rows[d.stem] = {"words_summary": len(d.read_text().split()), "words_text": len(text.split()),
                        "headings_found_in_text": len(arts), "articles_named": len(set(named)),
                        "named_but_not_found": sorted(set(missing)), "lines_naming_no_article": bare,
                        "first_line": lines[0]}
        if packets:
            packets.mkdir(parents=True, exist_ok=True)
            (packets / d.name).write_text("\n".join(packet))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=1) + "\n")
    n = len(rows)
    nohead = [k for k, r in rows.items() if r["headings_found_in_text"] < 10]
    withmiss = {k: r["named_but_not_found"] for k, r in rows.items() if r["named_but_not_found"] and k not in nohead}
    print(n, "summaries;", sum(r["articles_named"] for r in rows.values()), "articles named")
    print("texts whose articles the script cannot find by heading:", len(nohead), nohead[:40])
    print("summaries naming an article the text does not have:", len(withmiss))
    for k, v in list(withmiss.items())[:60]:
        print("  ", k, v[:12], f"({len(v)} of {rows[k]['articles_named']})")
    print("summaries with a line that names no article:", sum(1 for r in rows.values() if r["lines_naming_no_article"]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
