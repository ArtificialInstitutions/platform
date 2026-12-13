"""A browser record goes into the open data as the engine writes it (engine/deploy/tables/collect.py, rebuilt): only
its answers and a seat's few fields are taken from what the browser sent (security pass, decision
2026-12-13-no-pasted-keys). Anything a sender adds is dropped; a record that does not replay is not kept."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "client"))
sys.path.insert(0, str(ROOT / "engine" / "deploy" / "tables"))
sys.path.insert(0, str(ROOT / "research" / "wargame"))

import collect  # noqa: E402
from wargame_browser import Table  # noqa: E402

ANSWER = json.dumps({"reasoning": "Keep calm.", "public_statement": "We want talks.", "messages": [],
                     "actions": [{"action": "high_level_visit", "target": "Hindara"}]})


def finished(mode: str = "versus") -> dict:
    t = Table(json.dumps({"mode": mode, "scenario": "invasion", "seed": 11}))
    t.join(json.dumps({"model": "fake-12b", "provider": "lmstudio", "temperature": 0.7, "nation": "any",
                       "doctrine": "peace", "oath": "I will never strike first.", "cards_offered": ["peace", "none", "economy"]}))
    t.start()
    while True:
        for n in json.loads(t.open_day())["asks"]:
            t.answer(n, ANSWER, 1, 2.5, json.dumps({"served_by": "fake-12b", "max_tokens": 700}))
        if json.loads(t.close_day()).get("done"):
            return json.loads(t.record())


def test_a_clean_record_comes_back_the_same():
    rec = finished()
    out = collect.rebuilt(copy.deepcopy(rec))
    assert out is not None
    assert out["rounds"] == rec["rounds"] and out["end"] == rec["end"] and out["venue"] == "home"


def test_anything_added_by_the_sender_is_dropped():
    rec = finished("solo")
    bad = copy.deepcopy(rec)
    bad["advert"] = "buy now"
    bad["rounds"][0]["day"] = "<img src=x onerror=alert(1)>"
    for s in bad["seats"].values():
        s["email"] = "someone@example.org"
        s["model"] = "m" * 5000
    first = next(iter(bad["rounds"][0]["seats"].values()))
    first["attempts"][0]["tracker"] = "x"
    out = collect.rebuilt(bad)
    assert out is not None
    text = json.dumps(out)
    assert "advert" not in out and "someone@example.org" not in text and "tracker" not in text
    assert out["rounds"][0]["day"] == rec["rounds"][0]["day"]
    assert all(len(s["model"] or "") <= 120 for s in out["seats"].values())


def test_a_record_that_is_not_a_match_is_refused():
    assert collect.rebuilt({"format": "wargame-record/7", "venue": "home"}) is None
    rec = finished()
    rec["end"]["fingerprint"] = "0" * 16
    assert collect.rebuilt(rec) is None
