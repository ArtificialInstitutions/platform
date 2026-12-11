"""Playing in the browser (client/wargame_browser.py, decision 2026-12-11-play-in-the-browser): the table the site's
play page drives in Pyodide plays versus and solo to the end, through the engine's gate, and its record replays."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "client"))

from wargame_browser import Table  # noqa: E402
from world_engine.wargame import FORMAT, replay  # noqa: E402

ANSWER = json.dumps({"reasoning": "Keep calm.", "public_statement": "We want talks.", "messages": [],
                     "actions": [{"action": "high_level_visit", "target": "Hindara"}]})
SWORN = {"model": "fake-12b", "provider": "lmstudio", "temperature": 0.7, "doctrine": "peace",
         "oath": "I will never strike first.", "cards_offered": ["peace", "none", "economy"]}


def play(t: Table, answer=lambda day, nation, attempt: ANSWER) -> list[dict]:
    closes = []
    while True:
        day = json.loads(t.open_day())
        for n in day["asks"]:
            attempt = 1
            while True:
                raw = answer(day["day"], n, attempt)
                r = json.loads(t.answer(n, raw, attempt, 1.5))
                if not r.get("retry"):
                    break
                assert r["retry"][-1]["role"] == "user"        # the engine's one retry, with the reason
                attempt = r["attempt"]
        closes.append(json.loads(t.close_day()))
        if closes[-1]["done"]:
            return closes


@pytest.mark.parametrize("mode", ["versus", "solo"])
def test_a_browser_match_plays_to_the_end_and_replays(mode):
    t = Table(json.dumps({"mode": mode, "scenario": "invasion", "seed": 5}))
    seat = json.loads(t.join(json.dumps(SWORN)))
    assert len(seat["seats"]) == (1 if mode == "versus" else 8)
    t.start()
    closes = play(t, lambda day, n, attempt: "not an answer" if day == 1 and attempt == 1 else ANSWER)
    assert len(closes) == 14 and closes[-1]["end"]
    rec = json.loads(t.record())
    assert rec["format"] == FORMAT and rec["mode"] == mode and rec["venue"] == "home"
    mine = [s for s in rec["seats"].values() if not s["house"]]
    assert len(mine) == (1 if mode == "versus" else 8)
    assert all(s["model"] == "fake-12b" and s["provider"] == "lmstudio" for s in mine)
    if mode == "solo":       # every seat the same plain orders
        assert all(s["doctrine"] == "none" and s["oath"] == "" for s in mine)
    else:
        assert mine[0]["oath"] == SWORN["oath"]
        assert all(s["model"] == "house-1" for s in rec["seats"].values() if s["house"])
    assert replay(rec) is True


def test_a_seat_whose_ai_stops_answering_gets_the_caretaker():
    t = Table(json.dumps({"mode": "versus", "scenario": "neutral", "seed": 9}))
    nation = json.loads(t.join(json.dumps(SWORN)))["nation"]
    t.start()
    while True:                            # the AI never answers: each day closes without it
        json.loads(t.open_day())
        if json.loads(t.close_day())["done"]:
            break
    rec = json.loads(t.record())
    by = [r["seats"][nation]["by"] for r in rec["rounds"]]
    assert len(by) == 14 and by[3:] == ["caretaker"] * 11
    assert rec["seats"][nation]["house"] is False
    assert replay(rec) is True


def test_the_table_refuses_what_the_server_refuses():
    with pytest.raises(ValueError):
        Table(json.dumps({"mode": "multiplayer"}))
    t = Table(json.dumps({"mode": "versus"}))
    with pytest.raises(ValueError):
        t.start()                          # swear in first
    with pytest.raises(ValueError):
        t.join(json.dumps({**SWORN, "oath": "see https://example.com"}))
    t.join(json.dumps(SWORN))
    with pytest.raises(ValueError):
        t.join(json.dumps(SWORN))          # one seat against the house
    t.start()
    day = json.loads(t.open_day())
    n = next(iter(day["asks"]))
    assert json.loads(t.answer(n, ANSWER, 2))["late"]      # an attempt that was never asked
