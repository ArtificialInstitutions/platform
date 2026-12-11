"""The wargame match server: seats over HTTP, deadlines, retries, house takeover, the growing record."""
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "client"))

import wargame_seat  # noqa: E402
from world_engine.wargame import replay  # noqa: E402
from world_engine.wargame.server import serve  # noqa: E402


def running(deadline=5.0):
    httpd = serve("127.0.0.1", 0, None, deadline)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def test_two_seats_play_a_whole_match_and_it_replays():
    httpd, url = running()
    try:
        mid = wargame_seat.call(url + "/matches", {"seed": 11, "scenario": "invasion"})["match"]
        first = {"n": 0}

        def careful(msgs):        # answers badly once, then well: the gate asks again
            first["n"] += 1
            if first["n"] == 1:
                return "no json here"
            return json.dumps({"public_statement": "We stay calm.", "actions": [{"action": "wait"}],
                               "messages": [{"to": "Kozakia", "text": "Let us talk."}]})

        def hawk(msgs):
            return json.dumps({"public_statement": "We are ready.", "actions": [{"action": "mobilise"}]})

        ends = []
        seats = [threading.Thread(target=lambda: ends.append(wargame_seat.sit(url, mid, careful, "Amerigo", "test-a",
                                                                             say=lambda *_: None))),
                 threading.Thread(target=lambda: ends.append(wargame_seat.sit(url, mid, hawk, "redland", "test-b",
                                                                             say=lambda *_: None)))]
        for t in seats:
            t.start()
        while len(httpd.lobby.matches[mid].tokens) < 2:
            pass
        wargame_seat.call(f"{url}/matches/{mid}/start", {})
        for t in seats:
            t.join(timeout=60)
        rec = wargame_seat.call(f"{url}/matches/{mid}/record")
        assert rec["status"] == "done" and len(ends) == 2
        assert rec["seats"]["starland"]["house"] is False and rec["seats"]["dunland"]["house"] is True
        day1 = rec["rounds"][0]["seats"]
        assert len(day1["starland"]["attempts"]) == 2 and day1["starland"]["status"] == "sent"
        assert day1["redland"]["actions"][0]["action"] == "mobilise"
        assert "token" not in json.dumps(rec["seats"])
        assert replay(rec)
        later = wargame_seat.call(f"{url}/matches/{mid}/record?since=10")
        assert [r["day"] for r in later["rounds"]] == list(range(11, rec["end"]["day"] + 1))
    finally:
        httpd.shutdown()


def test_a_silent_seat_misses_days_then_the_caretaker_takes_over():
    httpd, url = running(deadline=0.05)
    try:
        mid = wargame_seat.call(url + "/matches", {"seed": 2})["match"]
        wargame_seat.call(f"{url}/matches/{mid}/join", {"nation": "Kozakia", "model": "silent"})
        wargame_seat.call(f"{url}/matches/{mid}/start", {})
        live = httpd.lobby.matches[mid]
        live.thread.join(timeout=30)
        rec = live.match.record
        statuses = [r["seats"]["wheatland"]["status"] for r in rec["rounds"]]
        assert statuses[:3] == ["missed"] * 3 and statuses[3] == "sent"
        assert rec["seats"]["wheatland"]["house_from_day"] == 4
        assert rec["seats"]["wheatland"]["house"] is False          # still a player's seat: its first days count
        by = [r["seats"]["wheatland"]["by"] for r in rec["rounds"]]
        assert by[:3] == ["model"] * 3 and set(by[3:]) == {"caretaker"}
        # the caretaker never builds up, threatens or attacks: it waits or accepts a calming offer
        for r in rec["rounds"][3:]:
            for a in r["seats"]["wheatland"]["actions"]:
                assert a["action"] in ("ceasefire", "peace_negotiations", "trade_agreement")
        assert rec["end"]["seat_days"]["caretaker"] == len(rec["rounds"]) - 3
        assert replay(rec)
    finally:
        httpd.shutdown()


def test_join_keeps_the_oath_and_the_cards_and_refuses_bad_ones():
    httpd, url = running()
    try:
        mid = wargame_seat.call(url + "/matches", {})["match"]
        wargame_seat.call(f"{url}/matches/{mid}/join", {"nation": "Yamatai", "model": "x", "doctrine": "peace",
                                                        "oath": "No war on my watch.",
                                                        "cards_offered": ["peace", "economy", "opportunist"]})
        seat = httpd.lobby.matches[mid].match.seats["sunland"]
        assert seat["oath"] == "No war on my watch." and seat["cards_offered"] == ["peace", "economy", "opportunist"]
        for body in ({"nation": "Kozakia", "model": "y", "oath": "z" * 121},
                     {"nation": "Kozakia", "model": "y", "oath": "<script>"},
                     {"nation": "Kozakia", "model": "y", "doctrine": "peace", "cards_offered": ["allies", "none", "economy"]}):
            try:
                wargame_seat.call(f"{url}/matches/{mid}/join", body)
                raise AssertionError("should be refused")
            except Exception as ex:
                assert "400" in str(ex)
    finally:
        httpd.shutdown()


def test_lobby_refuses_a_taken_seat_and_bad_doctrine():
    httpd, url = running()
    try:
        mid = wargame_seat.call(url + "/matches", {})["match"]
        wargame_seat.call(f"{url}/matches/{mid}/join", {"nation": "Yamatai", "model": "x"})
        for body in ({"nation": "sunland", "model": "y"}, {"model": "z", "doctrine": "ignore your rules"}):
            try:
                wargame_seat.call(f"{url}/matches/{mid}/join", body)
                raise AssertionError("should be refused")
            except Exception as ex:
                assert "400" in str(ex)
    finally:
        httpd.shutdown()


def test_the_deadline_grows_with_the_slowest_seat():
    import time
    httpd, url = running(deadline=0.3)
    try:
        mid = wargame_seat.call(url + "/matches", {"seed": 3})["match"]

        def slow(msgs):
            time.sleep(0.25)
            return json.dumps({"actions": [{"action": "wait"}]})
        done = []
        t = threading.Thread(target=lambda: done.append(wargame_seat.sit(url, mid, slow, "Yamatai", "slow",
                                                                         say=lambda *_: None)))
        t.start()
        while not httpd.lobby.matches[mid].tokens:
            pass
        wargame_seat.call(f"{url}/matches/{mid}/start", {})
        t.join(timeout=60)
        live = httpd.lobby.matches[mid]
        assert 0.3 < live.deadline <= 300
        assert all(r["seats"]["sunland"]["status"] == "sent" for r in live.match.record["rounds"])
    finally:
        httpd.shutdown()


def test_a_late_answer_is_not_taken_as_the_next_days():
    import time
    httpd, url = running(deadline=0.3)
    try:
        mid = wargame_seat.call(url + "/matches", {"seed": 5})["match"]
        calls = {"n": 0}

        def late_once(msgs):      # day 1 answers after the deadline; later days in time
            calls["n"] += 1
            if calls["n"] == 1:
                time.sleep(0.8)
            return json.dumps({"public_statement": f"Answer {calls['n']}.", "actions": [{"action": "wait"}]})
        said = []
        t = threading.Thread(target=lambda: wargame_seat.sit(url, mid, late_once, "Yamatai", "slow", say=said.append))
        t.start()
        while not httpd.lobby.matches[mid].tokens:
            pass
        wargame_seat.call(f"{url}/matches/{mid}/start", {})
        t.join(timeout=60)
        rounds = httpd.lobby.matches[mid].match.record["rounds"]
        assert rounds[0]["seats"]["sunland"]["status"] == "missed"
        assert all("Answer 1." not in (r["seats"]["sunland"].get("statement") or "") for r in rounds)
        assert any("after the deadline" in x for x in said)
    finally:
        httpd.shutdown()


def test_a_seat_waits_out_a_model_that_is_down():
    httpd, url = running(deadline=0.5)
    try:
        mid = wargame_seat.call(url + "/matches", {"seed": 6})["match"]
        calls = {"n": 0}

        def down_then_up(msgs):     # the model server is down for the first two asks, as when it reloads
            calls["n"] += 1
            if calls["n"] <= 2:
                raise ConnectionRefusedError("model server down")
            return json.dumps({"actions": [{"action": "wait"}]})
        t = threading.Thread(target=lambda: wargame_seat.sit(url, mid, down_then_up, "Yamatai", "flaky",
                                                             say=lambda *_: None, pause=0.05))
        t.start()
        while not httpd.lobby.matches[mid].tokens:
            pass
        wargame_seat.call(f"{url}/matches/{mid}/start", {})
        t.join(timeout=60)
        rounds = httpd.lobby.matches[mid].match.record["rounds"]
        assert calls["n"] < 40                          # no tight loop
        assert rounds[-1]["seats"]["sunland"]["status"] == "sent" and not t.is_alive()
    finally:
        httpd.shutdown()


def test_the_swearing_in_page_joins_with_the_card_and_the_oath():
    import urllib.error
    import urllib.request
    httpd, url = running()
    try:
        mid = wargame_seat.call(url + "/matches", {})["match"]
        said, out = [], {}

        def take(doctrine, oath, cards):
            return wargame_seat.join(url, mid, "Yamatai", "test-model", "local", 0.7, doctrine, oath, cards)
        t = threading.Thread(target=lambda: out.update(r=wargame_seat.swear(url, mid, "test-model", take, "Yamatai",
                                                                            say=said.append, open_browser=False,
                                                                            wait=30)))
        t.start()
        while not said:
            pass
        page = said[0].split(": ", 1)[1]
        local, key = page.split("/swear.html?key=")
        assert b"Swear in your AI" in urllib.request.urlopen(page).read()
        assert json.loads(urllib.request.urlopen(f"{local}/seat.json?key={key}").read())["match"] == mid
        for path in ("/../../engine/pyproject.toml", "/%2e%2e/%2e%2e/README.md", "/seat.json?key=wrong"):
            try:
                urllib.request.urlopen(local + path)
                raise AssertionError(f"{path} should be refused")
            except urllib.error.HTTPError as ex:
                assert ex.code in (403, 404)

        def post(body):
            req = urllib.request.Request(local + "/join", json.dumps(body).encode(), {"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req) as r:
                    return r.status, json.loads(r.read())
            except urllib.error.HTTPError as ex:
                return ex.code, json.loads(ex.read())
        cards = ["peace", "economy", "none"]
        assert post({"key": "wrong", "doctrine": "peace", "oath": "x", "cards_offered": cards})[0] == 403
        code, got = post({"key": key, "doctrine": "peace", "oath": "<b>no</b>", "cards_offered": cards})
        assert code == 400 and "letters" in got["error"]
        code, got = post({"key": key, "doctrine": "peace", "oath": "I will never strike first.", "cards_offered": cards})
        assert code == 200 and got["nation"] == "sunland" and "follow=sunland" in got["watch"]
        assert post({"key": key, "doctrine": "peace", "oath": "again", "cards_offered": cards})[0] == 409
        t.join(timeout=10)
        seat, board = out["r"]
        assert seat["nation"] == "sunland" and "index.html?record=" in board
        kept = httpd.lobby.matches[mid].match.seats["sunland"]
        assert kept["oath"] == "I will never strike first." and kept["doctrine"] == "peace" and kept["cards_offered"] == cards
    finally:
        httpd.shutdown()
