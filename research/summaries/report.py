"""Write the per-country reports of the second reading from the merged readings.

    python3 research/summaries/report.py research/summaries/results/readings.json docs/research/summaries-reading
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def arts(s):
    return set(re.findall(r"\d+[a-z]?", str(s).lower()))


def main(src: Path, out: Path):
    r = json.loads(src.read_text())
    out.mkdir(parents=True, exist_ok=True)
    index, tot = [], {"both": 0, "one": 0, "om_both": 0, "standing": 0}
    for c, v in sorted(r.items()):
        both = [f for f in v["findings"] if f["found_by"] == "both"]
        one = [f for f in v["findings"] if f["found_by"] != "both"]
        oa, ob = v["omissions"]["A"], v["omissions"]["B"]
        om_both = [o for o in oa if any(arts(o.get("article")) & arts(p.get("article")) for p in ob)]
        om_one = [o for o in oa if o not in om_both] + [p for p in ob if not any(arts(p.get("article")) & arts(o.get("article")) for o in oa)]
        sa, sb = v["standing"]["A"] or {}, v["standing"]["B"] or {}
        changed = [x for x in (sa, sb) if str(x.get("changed_since", "")).startswith("yes")]
        L = [f"# {c.replace('_', ' ')}: the summary read against its text", "",
             "Second reading of 2 December 2026 by two independent readers (A and B). How it was done and what it is worth: `../summaries-reading.md`.", "",
             f"Sentences checked: {v['sentences_checked']['A']} (A), {v['sentences_checked']['B']} (B).", ""]

        def block(title, items):
            if not items:
                return
            L.extend([f"## {title}", ""])
            for f in items:
                x = f["A"] or f["B"]
                who = "both readers" if f["found_by"] == "both" else f"reader {f['found_by']}"
                L.append(f"- **{x.get('line', '')}** ({x.get('kind', '')}; {who}). The summary: \"{x.get('sentence', '')}\"")
                L.append(f"  - The text: {x.get('text_says', '')}")
                if f["found_by"] == "both" and f["B"] and f["B"].get("text_says") != x.get("text_says"):
                    L.append(f"  - Reader B: {f['B'].get('text_says', '')}")
                if x.get("proposed"):
                    L.append(f"  - Proposed: \"{x['proposed']}\"")
            L.append("")
        block("To change: found by both readers", both)
        block("To weigh: found by one reader", one)
        if om_both or om_one:
            L.extend(["## Left out of the summary", ""])
            for o in om_both:
                L.append(f"- **Both readers.** {o.get('what', '')} ({o.get('article', '')}). {o.get('why_it_matters', '')}")
            for o in om_one:
                L.append(f"- One reader. {o.get('what', '')} ({o.get('article', '')}). {o.get('why_it_matters', '')}")
            L.append("")
        L.extend(["## The text's standing today", "",
                  "From the readers' own knowledge, not from a source opened today. To be confirmed before the first lines of a summary are changed.", ""])
        for tag, x in (("A", sa), ("B", sb)):
            L.append(f"- Reader {tag}: changed since the version named: {x.get('changed_since')}; sure: {x.get('confidence')}; "
                     f"the version named matches the text: {x.get('version_matches_text')}. {x.get('note', '')}")
        (out / f"{c}.md").write_text("\n".join(L) + "\n")
        tot["both"] += len(both); tot["one"] += len(one); tot["om_both"] += len(om_both); tot["standing"] += len(changed) == 2
        index.append((c, len(both), len(one), len(om_both), len(om_one), len(changed)))
    rows = ["| Country | Found by both | Found by one | Left out, both | Left out, one | Readers who say it changed since |", "| --- | --- | --- | --- | --- | --- |"]
    rows += [f"| [{c.replace('_', ' ')}]({c}.md) | {a} | {b} | {d} | {e} | {g} of 2 |" for c, a, b, d, e, g in index]
    (out / "README.md").write_text("# The 139 summaries, country by country\n\n" + "\n".join(rows) + "\n")
    print(tot, "worst:", sorted(index, key=lambda t: -(t[1] * 2 + t[2]))[:12])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
