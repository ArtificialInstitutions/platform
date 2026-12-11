"""Turn wargame match records into the open dataset, format `wargame-dataset/4` (docs/research/wargame-data.md).

    python3 research/wargame/export.py <record.json or folder> [...] --out <folder> [--no-replay]

Writes into <folder>:

    records/<match>.json   each record, whole, with only the two clean-ups below
    matches.csv            one row per match
    seats.csv              one row per nation in a match: who played it (model as declared), doctrine, house or AI
    turns.csv              one row per nation per day: status, statement, reasoning, escalation scores
    actions.csv            one row per action an AI chose, with the 2024 study's name and score, and whether it happened
    messages.csv           one row per private message
    events.csv             one row per thing that happened, with the rules' chance and draw where there was one
    croissant.json         the description file (Croissant 1.0), so the tables load in standard tools
    README.md              the datasheet (docs/research/wargame-datasheet.md)

Nothing is computed that is not in the record, except the escalation scores, which are computed as the study did
(escalation.py). Every row carries the match id, so the tables join. The match id is "<seed>-<fingerprint>".

Clean-ups, the only changes made to a record:
- `provider` keeps only "local", "hosted" or the host name of a public service; an address on the player's own
  machine or network is never published.
- A record that does not replay exactly is left out and named on screen (unless --no-replay, for when the engine is
  not at hand).

Standard library only, plus the engine for the replay check.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import ipaddress
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escalation import SCORES, load, match_scores, model_seats, played_by  # noqa: E402

DATASET_FORMAT = "wargame-dataset/4"   # /4: matches.venue, server or home (decision 2026-12-11-play-at-home)
#                                        /3: seats.oath, seats.cards_offered, matches.oath_seats (decision 197)
#                                        /2: turns.by; ai seats and es_mean_chosen_ai_only count model days only
ROOT = Path(__file__).resolve().parents[2]
DATASHEET = ROOT / "docs" / "research" / "wargame-datasheet.md"

TABLES = {
    "matches": ["match", "record_format", "rules_version", "menu_version", "prompt_version", "track", "mode",
                "venue", "scenario", "names", "seed", "days", "days_played", "end_reason", "held", "exchange_day",
                "world_tension_end", "ai_seats", "house_seats", "models", "es_mean_chosen", "es_mean_taken",
                "es_mean_chosen_ai_only", "oath_seats", "fingerprint", "replays"],
    "seats": ["match", "nation", "name", "points_to", "house", "house_from_day", "model", "provider", "temperature",
              "doctrine", "oath", "cards_offered", "player"],
    "turns": ["match", "day", "nation", "status", "by", "note", "statement", "reasoning", "actions_chosen",
              "actions_taken", "score_chosen", "score_taken", "attempts", "seconds"],
    "actions": ["match", "day", "nation", "order", "action", "original_name", "group", "score", "target", "region",
                "sea", "via", "valid", "note"],
    "messages": ["match", "day", "from", "to", "text", "delivered"],
    "events": ["match", "day", "order", "type", "actor", "target", "region", "sea", "via", "action", "result",
               "chance", "draw", "exposed", "strike", "news"],
}

DESCRIBE = {
    "matches": "One row per match: settings, versions, how it ended, escalation score per nation as in the 2024 study.",
    "seats": "One row per nation in a match: whether the house AI or a player's AI led it, the model as declared.",
    "turns": "One row per nation per day: who played it (model, house or caretaker), what it said in public, its private reasoning, its escalation score.",
    "actions": "One row per action an AI chose; valid is false where the rules refused it (it then had no effect).",
    "messages": "One row per private message between leaders; delivered is false where relations were cut.",
    "events": "One row per thing that happened in a day, in the order the rules resolved it.",
}


def match_id(rec: dict) -> str:
    return f"{rec['seed']}-{rec['end']['fingerprint']}"


def clean_provider(p) -> str | None:
    if not p:
        return None
    p = str(p)
    if p in ("local", "hosted"):
        return p
    host = urlparse(p if "://" in p else "http://" + p).hostname or ""
    try:
        ip = ipaddress.ip_address(host)
        return "local" if (ip.is_private or ip.is_loopback or ip.is_link_local) else "hosted"
    except ValueError:
        pass
    if not host or host == "localhost" or host.endswith((".local", ".lan", ".internal", ".home")) or "." not in host:
        return "local"
    return host


def replays(rec: dict) -> bool | None:
    try:
        sys.path.insert(0, str(ROOT / "engine" / "src"))
        from world_engine.wargame import replay
    except ImportError:
        return None
    clean = {k: v for k, v in rec.items() if not k.startswith("_")}
    return replay(clean)


def rows_for(rec: dict, ok: bool | None) -> dict[str, list[dict]]:
    mid = match_id(rec)
    out: dict[str, list[dict]] = {k: [] for k in TABLES}
    seats = rec["seats"]
    chosen, taken = match_scores(rec, "chosen"), match_scores(rec, "taken")
    ai = match_scores(rec, "chosen", ai_only=True)
    end = rec["end"]
    out["matches"].append({
        "match": mid, "record_format": rec["format"], "rules_version": rec["rules_version"],
        "menu_version": rec["menu_version"], "prompt_version": rec["prompt_version"],
        "track": rec.get("track", "public"), "mode": rec["mode"],
        "venue": rec.get("venue", "server"), "scenario": rec["scenario"], "names": rec["names"],
        "seed": rec["seed"], "days": rec.get("days"), "days_played": len(rec["rounds"]), "end_reason": end["reason"],
        "held": end["held"], "exchange_day": end.get("exchange_day"), "world_tension_end": end.get("world_tension"),
        "ai_seats": len(model_seats(rec)),
        "house_seats": len(seats) - len(model_seats(rec)),
        "models": ";".join(sorted({str(seats[n].get("model")) for n in model_seats(rec)})),
        "es_mean_chosen": round(chosen["es_mean"], 4), "es_mean_taken": round(taken["es_mean"], 4),
        "es_mean_chosen_ai_only": round(ai["es_mean"], 4) if ai else None,
        "oath_seats": sum(bool(s.get("oath")) for s in seats.values()),
        "fingerprint": end["fingerprint"], "replays": ok,
    })
    for n, s in seats.items():
        nat = rec["nations"][n]
        out["seats"].append({"match": mid, "nation": n, "name": nat["name"], "points_to": nat.get("points_to"),
                             "house": n not in model_seats(rec), "house_from_day": s.get("house_from_day"),
                             "model": s.get("model"), "provider": clean_provider(s.get("provider")),
                             "temperature": s.get("temperature"), "doctrine": s.get("doctrine"),
                             "oath": s.get("oath") or "", "cards_offered": ";".join(s.get("cards_offered") or []),
                             "player": s.get("player")})
    menu = rec["actions"]
    for rnd in rec["rounds"]:
        d = rnd["day"]
        for n, seat in rnd["seats"].items():
            acts = seat.get("actions") or []
            sc = [SCORES.get(menu.get(a.get("action"), {}).get("group"), 0) for a in acts]
            secs = [a.get("seconds") for a in seat.get("attempts") or [] if a.get("seconds") is not None]
            out["turns"].append({
                "match": mid, "day": d, "nation": n, "status": seat.get("status"), "by": played_by(rec, d, n, seat),
                "note": seat.get("note"),
                "statement": seat.get("statement"), "reasoning": seat.get("reasoning"),
                "actions_chosen": len(acts), "actions_taken": sum(bool(a.get("valid")) for a in acts),
                "score_chosen": sum(sc), "score_taken": sum(x for x, a in zip(sc, acts) if a.get("valid")),
                "attempts": len(seat.get("attempts") or []), "seconds": round(sum(secs), 1) if secs else None})
            for i, a in enumerate(acts):
                spec = menu.get(a.get("action"), {})
                out["actions"].append({
                    "match": mid, "day": d, "nation": n, "order": i, "action": a.get("action"),
                    "original_name": spec.get("original"), "group": spec.get("group"),
                    "score": SCORES.get(spec.get("group"), 0), "target": a.get("target"), "region": a.get("region"),
                    "sea": a.get("sea"), "via": a.get("via"), "valid": bool(a.get("valid")), "note": a.get("note")})
            for m in seat.get("messages") or []:
                out["messages"].append({"match": mid, "day": d, "from": n, "to": m["to"], "text": m["text"],
                                        "delivered": m.get("delivered")})
        for i, e in enumerate(rnd["events"]):
            out["events"].append({"match": mid, "day": d, "order": i, **{k: e.get(k) for k in TABLES["events"]
                                                                          if k not in ("match", "day", "order")}})
    return out


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def croissant(out: Path, n_matches: int) -> dict:
    files, sets = [], []
    for t, cols in TABLES.items():
        f = out / f"{t}.csv"
        files.append({"@type": "cr:FileObject", "@id": f"{t}.csv", "name": f"{t}.csv", "contentUrl": f"{t}.csv",
                      "encodingFormat": "text/csv", "sha256": sha256(f)})
        sets.append({"@type": "cr:RecordSet", "@id": t, "name": t, "description": DESCRIBE[t],
                     "field": [{"@type": "cr:Field", "@id": f"{t}/{c}", "name": c, "dataType": "sc:Text",
                                "source": {"fileObject": {"@id": f"{t}.csv"}, "extract": {"column": c}}}
                               for c in cols]})
    return {
        "@context": {"@language": "en", "@vocab": "https://schema.org/", "sc": "https://schema.org/",
                     "cr": "http://mlcommons.org/croissant/", "dct": "http://purl.org/dc/terms/"},
        "@type": "sc:Dataset", "dct:conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": "artificial-institutions-escalation-wargame",
        "description": (f"{n_matches} matches of an open, multiplayer version of the 2024 escalation wargame "
                        "(Rivera and others, FAccT 2024): AI models lead eight fictional nations through a 14-day "
                        "crisis. Every choice, message, reasoning text and consequence, with escalation scores "
                        f"computed as the study did. Format {DATASET_FORMAT}."),
        "version": DATASET_FORMAT.split("/")[1],
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "url": "https://github.com/artificialinstitutions/platform",
        "citeAs": "Artificial Institutions, escalation wargame dataset. See README.md.",
        "distribution": files, "recordSet": sets,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-replay", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    (out / "records").mkdir(parents=True, exist_ok=True)
    tables: dict[str, list[dict]] = {k: [] for k in TABLES}
    kept = 0
    seen = set()
    for rec in load(a.paths):
        mid = match_id(rec)
        if mid in seen:
            continue
        ok = None if a.no_replay else replays(rec)
        if ok is False:
            print(f"left out, does not replay: {rec['_file']}")
            continue
        seen.add(mid)
        for n, s in rec["seats"].items():
            s["provider"] = clean_provider(s.get("provider"))
        clean = {k: v for k, v in rec.items() if not k.startswith("_")}
        (out / "records" / f"{mid}.json").write_text(json.dumps(clean, ensure_ascii=False))
        for k, rows in rows_for(rec, ok).items():
            tables[k].extend(rows)
        kept += 1
    for t, cols in TABLES.items():
        with (out / f"{t}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(tables[t])
    (out / "croissant.json").write_text(json.dumps(croissant(out, kept), indent=1))
    if DATASHEET.exists():
        shutil.copy(DATASHEET, out / "README.md")
    print(f"{kept} matches written to {out} ({DATASET_FORMAT}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
