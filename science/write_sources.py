"""Write docs/data/sources.md (datasets) and docs/data/literature.md (studies cited as evidence).

    python3 write_sources.py

Datasets come from science/sources.json. Studies are collected from every evidence text in the parameter
library, the policy blocks and the modules' own parameters, so the list never falls behind the engine, and
matched to science/literature.json, which says for each study whether it was found and whether the claim we
attribute to it was checked. engine/tests/test_evidence.py fails when the two disagree.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SCIENCE = Path(__file__).resolve().parent
ROOT = SCIENCE.parent
DOCS = ROOT / "docs" / "data"
sys.path.insert(0, str(ROOT / "engine" / "src"))

# surnames of more than one word are listed here by their first word
NAME = r"(?:van |von |de |De |Van |La |Osorio )?[A-Z][A-Za-zÀ-ÿ'\-]+"
AUTHORS = rf"({NAME}(?:(?:,\s*|,? and | & ){NAME})*(?: et al\.)?)"
CITE = re.compile(AUTHORS + r"\s*\(?(\d{4})[a-z]?\)?")
NOT_NAMES = {"IPCC", "UN", "UNDP", "OECD", "IMF", "WMO", "UCDP", "V-Dem", "SIPRI", "IGCC", "AR6", "WG1", "UNODC",
             "In", "Since", "From", "Before", "After", "The", "About", "Strategy", "Episodes", "Turkey", "Russia",
             "Poland", "Hungary", "France", "Sweden", "Germany", "Matlab", "Bangladesh", "Colombia", "Quebec",
             "Austria", "Finland", "Kenya", "Kong", "Georgia", "ICAC", "Institute", "CMIP", "WPP", "Ukraine",
             "Statistical", "Review", "Outlook", "Monitor", "Prospects", "Report", "Yearbook", "Energy", "Survey",
             "Lancet", "Science", "Nature", "Oregon", "Philippines", "Gallup", "Maddison", "Panel", "Copernicus",
             "Global", "Carbon", "Budget", "World", "Bank", "Happiness", "Fiscal", "Economic", "Database",
             "Development", "Human", "Gapminder", "Correlates", "War", "Clio", "Infra", "Cash", "Jobs", "Basic",
             "Pensions", "Glance", "Employment", "Calibrated", "Sized", "Size", "Design", "UK",
             "Finland's", "October", "Relations", "Ethnic", "Power"}


def datasets() -> list[str]:
    src = json.loads((SCIENCE / "sources.json").read_text())
    lines = ["# Data sources", "",
             "Every dataset the science layer and the engine use, with its citation, version, licence and use. "
             "Generated from `science/sources.json` by `science/write_sources.py`; edit the JSON, not this page. "
             "Entries marked \"to verify\" were written from general knowledge and are checked against the source "
             "before publication.", ""]
    for status in ("in use", "planned"):
        lines += [f"## {'In use' if status == 'in use' else 'Planned'}", ""]
        for key, s in src.items():
            if key.startswith("_") or s["status"] != status:
                continue
            lines += [f"### {s['name']}", "", s["citation"], ""]
            if s.get("doi"):
                lines.append(f"- DOI: {s['doi']}")
            lines += [f"- Where: {s['url']}", f"- Version: {s['version']}", f"- Licence: {s['licence']}",
                      f"- Retrieved: {s['retrieved']}", "- Used for:"]
            lines += [f"  - {u}" for u in s["used_for"]]
            if s.get("files"):
                lines.append("- Files: " + ", ".join(f"`{f}`" for f in s["files"]))
            lines.append("")
    return lines


def evidence_texts() -> list[tuple[str, str]]:
    """(where, evidence) for every parameter and policy effect the engine uses."""
    from world_engine.build import build_engine
    engine = build_engine()
    out = []
    for p in engine.parameters():
        out.append((p.name, p.evidence))
    return out


INITIALS = {"KC"}  # surnames written in capitals (Samir KC)


def citations_in(text: str) -> list[str]:
    """Every 'Authors (year)' named in one text."""
    out = []
    for names, year in CITE.findall(text):
        if not 1900 <= int(year) <= 2030:
            continue
        parts = [w.strip() for w in re.split(r",|\band\b|&|et al\.", names) if w.strip()]
        if parts and not any(w in NOT_NAMES or (w.isupper() and w not in INITIALS) for w in parts):
            out.append(f"{names.strip()} ({year})")
    return out


def citations() -> dict[str, set[str]]:
    """Every study in the engine's evidence texts, with the parts of the engine that cite it."""
    cites: dict[str, set[str]] = defaultdict(set)
    for where, text in evidence_texts():
        for c in citations_in(text):
            cites[c].add(where.split(".")[0] if not where.startswith("policy.") else "policy: " + where.split(".")[1])
    return cites


def registry() -> dict[str, dict]:
    return {k: v for k, v in json.loads((SCIENCE / "literature.json").read_text()).items() if not k.startswith("_")}


def literature() -> list[str]:
    cites, reg = citations(), registry()
    count = lambda status: sum(1 for c in cites if reg.get(c, {}).get("status") == status)
    lines = ["# Literature cited as evidence", "",
             "Every study named in the evidence of a parameter or a policy effect, and which parts of the engine "
             "rest on it. Generated by `science/write_sources.py` from the engine itself and from "
             "`science/literature.json`.", "",
             "Most of these citations were first written from memory, which is how wrong ones get in. Each study "
             "therefore has a status:", "",
             "- **claim checked**: the publication was found, and the figure or finding the engine attributes to it "
             "was read in its abstract or text;",
             "- **exists**: the publication was found; the attributed claim is still to check;",
             "- **unchecked**: written from memory, title and venue included.", "",
             f"{len(cites)} studies: {count('claim checked')} claim checked, {count('exists')} exist, "
             f"{count('unchecked')} unchecked. No result should be published as resting on an unchecked study.", "",
             "| Study | Title and venue | Status | Used in |", "| --- | --- | --- | --- |"]
    notes = []
    for c in sorted(cites, key=lambda s: (s.split()[0].lower(), s)):
        r = reg.get(c)
        if r is None:
            lines.append(f"| {c} | | **not in the registry** | {', '.join(sorted(cites[c]))} |")
            continue
        title = f"[{r['title']}]({r['url']})" if r.get("url") else r["title"]
        status = r["status"] + (f", {r['checked']}" if r.get("checked") else "")
        lines.append(f"| {c} | {title}. {r['where']} | {status} | {', '.join(sorted(cites[c]))} |")
        if r.get("note"):
            notes.append(f"- **{c}.** {r['note']}")
    if notes:
        lines += ["", "## What the checks found", "", *notes]
    return lines


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "sources.md").write_text("\n".join(datasets()) + "\n")
    lit = literature()
    (DOCS / "literature.md").write_text("\n".join(lit) + "\n")
    print(f"wrote docs/data/sources.md and docs/data/literature.md ({lit[10]})")


if __name__ == "__main__":
    main()
