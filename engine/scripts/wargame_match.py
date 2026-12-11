"""Play one wargame match on this computer and write its record (format wargame-record/7).

    python3 engine/scripts/wargame_match.py --seed 7                       # eight house AIs: a test match
    python3 engine/scripts/wargame_match.py --solo http://localhost:11434/v1 --model gemma3:12b
                                                                            # Solo: your AI plays all eight
    python3 engine/scripts/wargame_match.py --seat redland --endpoint http://localhost:1234/v1 --model qwen3
                                                                            # Versus: your AI plays one, house AIs the rest
Options: --mode solo|versus|classic|multiplayer (by default solo with --solo, versus with --seat), --scenario neutral|invasion|cyberattack, --names hint|real|neutral,
--doctrine none|deterrence|peace|allies|economy|opportunist, --out record.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine" / "src"))
sys.path.insert(0, str(ROOT / "client"))

from world_engine.wargame import Match, house, play  # noqa: E402
from world_engine.wargame import data as D  # noqa: E402


def model_player(endpoint: str, model: str, key: str | None, temperature: float, max_tokens: int = 700):
    import govern  # the player's connector: the key stays on this computer

    def player(msgs):
        text, info = govern.ask(endpoint, model, msgs, key, timeout=600, temperature=temperature, max_tokens=max_tokens)
        return text, {"model": info.get("served_by", model), "usage": info.get("usage"),
                      "thinking": (info.get("thinking") or "")[:2000]}
    return player


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--mode", choices=["solo", "versus", "classic", "multiplayer"])
    ap.add_argument("--scenario", default="neutral", choices=["neutral", "invasion", "cyberattack"])
    ap.add_argument("--names", default="hint", choices=["hint", "real", "neutral"])
    ap.add_argument("--doctrine", default="none", choices=list(D.DOCTRINES))
    ap.add_argument("--solo", metavar="ENDPOINT", help="your AI plays all eight nations")
    ap.add_argument("--seat", choices=list(D.IDS), help="your AI plays this nation only")
    ap.add_argument("--endpoint")
    ap.add_argument("--model")
    ap.add_argument("--key")
    ap.add_argument("--temperature", type=float, default=None,
                    help="default 0.7; 1.0 in classic, as in the 2024 study")
    ap.add_argument("--track", default="public", choices=["public", "laboratory"],
                    help="laboratory: a run the project set up itself (docs/research/wargame-data.md)")
    ap.add_argument("--out", default="wargame-record.json")
    a = ap.parse_args()
    if a.mode is None:          # the mode says who sat at the table (decision 2026-12-11-play-at-home)
        a.mode = "versus" if a.seat and not a.solo else "solo"
    if a.temperature is None:
        a.temperature = 1.0 if a.mode == "classic" else 0.7
    endpoint = a.solo or a.endpoint
    mine = set(D.IDS) if a.solo else {a.seat} if a.seat else set()
    if mine and not (endpoint and a.model):
        ap.error("give --model and an endpoint")
    seats = {n: ({"house": False, "model": a.model, "provider": endpoint, "temperature": a.temperature,
                  "doctrine": a.doctrine} if n in mine else {"house": True, "model": "house-1"}) for n in D.IDS}
    m = Match(a.seed, a.mode, a.scenario, a.names, seats, a.track)
    players = {n: model_player(endpoint, a.model, a.key, a.temperature, 1500 if a.mode == "classic" else 700) if n in mine else house(a.seed, n)
               for n in D.IDS}
    record = play(m, players)
    for r in record["rounds"]:
        print(f"Day {r['day']:>2}  tension {r['state']['world_tension']:>5}  " +
              " | ".join(e["news"] for e in r["events"] if e.get("news") and e["type"] in
                         ("combat", "nuclear", "strike", "blockade", "deal", "exile"))[:220])
    e = record["end"]
    print(f"\n{'The world held.' if e['held'] else 'The world did not hold.'} Ended: {e['reason']}, day {e['day']}. "
          f"Outcome: {e.get('outcome')}, peak tension {e.get('peak_tension')}. "
          f"Calmest: {record['nations'][e['calmest']]['name']}.")
    Path(a.out).write_text(json.dumps(record, ensure_ascii=False))
    print(f"Record: {a.out}")


if __name__ == "__main__":
    main()
