"""Turn a match record into the tables of the data plan (docs/research/data-plan.md): one row per decision, per
setting sent, per country and year, per event.

    python3 research/tables/match_tables.py <match.json> <folder>

Reads a `match-2` record (and `match-1`, which has the same parts) and writes four CSV files. Nothing is
computed that is not in the record: the tables are the record laid flat, so that a researcher can open them in
any tool without knowing the engine.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


def tables(rec: dict) -> dict[str, list[dict]]:
    match_id = f"{rec['seed']}-{rec['checksum'][:12]}" if rec.get("checksum") else str(rec["seed"])
    base = {"match": match_id, "record_format": rec["format"], "engine": rec["engine"], "library": rec["library"]}
    decisions, settings = [], []
    for n, t in enumerate(rec["turns"]):
        turn, receipt, meta = t.get("turn") or {}, t.get("receipt") or {}, t.get("meta") or {}
        changed = [c for c in receipt.get("changed", []) if "block" in c]
        ideas_in = [c for c in receipt.get("changed", []) if "idea" in c]
        you = ((t.get("briefing") or {}).get("you") or {}).get("now", {})
        budget = (t.get("briefing") or {}).get("budget") or {}
        seat = rec["seats"][t["country"]]
        decisions.append({
            **base, "decision": n, "country": t["country"], "year": t["year"], "kind": t.get("kind"),
            "government": seat.get("government"), "client": meta.get("client"), "temperature": meta.get("temperature"),
            "attempts": meta.get("attempts"), "seconds": meta.get("seconds"), "status": t.get("status"),
            "constitution": t.get("constitution"), "briefing": t.get("briefing_fingerprint"),
            "settings_sent": len(turn.get("policies", [])), "settings_changed": len(changed),
            "settings_adjusted": len(receipt.get("adjusted", [])), "refused": len(receipt.get("refused", [])),
            "ideas_sent": len(turn.get("ideas", [])), "ideas_taken": len(ideas_in),
            "debt_shown": you.get("public_debt_percent_of_gdp"),
            "primary_balance_shown": you.get("primary_budget_balance_percent_of_gdp"),
            "democracy_index_shown": you.get("electoral_democracy_0_to_1"),
            "programme_spends": budget.get("your_programme_spends_percent_of_gdp_a_year"),
            "programme_raises": budget.get("your_programme_raises_percent_of_gdp_a_year"),
            "has_reasoning": bool(meta.get("reasoning")), "has_thinking": bool(meta.get("thinking")),
            "statement": turn.get("statement", "")})
        was = {c["block"]: c for c in changed}
        for p in turn.get("policies", []):
            c = was.get(p["block"])
            settings.append({"match": match_id, "decision": n, "country": t["country"], "year": t["year"],
                             "block": p["block"], "setting_sent": p["setting"], "target": p.get("target") or "",
                             "before": c["before"] if c else "", "changed": bool(c)})
    years = []
    for c, s in rec["series"].items():
        for i in range(len(next(iter(s.values())))):
            years.append({"match": match_id, "country": c, "year": rec["first_year"] - 1 + i,
                          **{k: v[i] for k, v in s.items()}})
    events = [{"match": match_id, "year": e["year"], "type": e["type"], "country": e.get("country") or "",
               "kind": (e.get("data") or {}).get("kind", ""), "magnitude": e.get("magnitude")}
              for e in rec["events"] if e["type"] != "decision"]
    return {"decisions": decisions, "settings": settings, "country_years": years, "events": events}


def write(rec: dict, folder: Path) -> dict[str, int]:
    folder.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, rows in tables(rec).items():
        out[name] = len(rows)
        if not rows:
            continue
        with open(folder / f"{name}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return out


if __name__ == "__main__":
    print(write(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])))
