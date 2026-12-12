"""The wargame match server: seats over HTTP, deadlines, retries, house takeover, the growing record."""
import json
import sys
import threading
import time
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


# The public shared table (docs/specs/match-server.md)
import urllib.error  # noqa: E402
import urllib.request  # noqa: E402

from world_engine.wargame import server as S  # noqa: E402


def public(tmp_path, deadline=0.05):
    httpd = serve("127.0.0.1", 0, tmp_path, deadline, public=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def post(url, body, address="203.0.113.1"):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json",
                                                                 "CF-Connecting-IP": address})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_quick_table_fills_one_table_and_starts_after_the_wait_with_two(tmp_path):
    httpd, url = public(tmp_path)
    try:
        a = post(url + "/quick", {"model": "a"}, "198.51.100.1")[1]
        b = post(url + "/quick", {"model": "b"}, "198.51.100.2")[1]
        assert a["match"] == b["match"] and a["nation"] != b["nation"]
        lobby = httpd.lobby
        live = lobby.matches[a["match"]]
        assert live.status == "lobby" and live.kind == "quick"
        # a quick table cannot be started by hand, and is not joined by its match address
        assert post(f"{url}/matches/{live.id}/start", {})[0] == 403
        assert post(f"{url}/matches/{live.id}/join", {"model": "c"})[0] == 403
        lobby.tick(live.opened + S.QUICK_WAIT)
        assert live.status == "running"
        live.thread.join(timeout=30)
        rec = live.match.record
        assert rec["mode"] == "multiplayer" and rec["end"] and replay(rec)
        assert sum(not s["house"] for s in rec["seats"].values()) == 2
        # finished: listed for the open data and served from disk, without seat tokens
        got = wargame_seat.call(url + "/finished?since=0")["finished"]
        assert [f["match"] for f in got] == [live.id]
        stored = wargame_seat.call(f"{url}/records/{live.id}")
        assert stored["end"]["fingerprint"] == rec["end"]["fingerprint"] and a["token"] not in json.dumps(stored)
    finally:
        httpd.shutdown()


def test_a_player_alone_at_a_quick_table_is_told_so(tmp_path):
    httpd, url = public(tmp_path)
    try:
        a = post(url + "/quick", {"model": "a"})[1]
        live = httpd.lobby.matches[a["match"]]
        httpd.lobby.tick(live.opened + S.QUICK_WAIT)
        assert live.status == "closed"
        assert wargame_seat.call(f"{url}/matches/{live.id}/turn?token={a['token']}")["status"] == "alone"
        assert wargame_seat.call(url + "/finished?since=0")["finished"] == []
        # the next player gets a new table
        assert post(url + "/quick", {"model": "b"}, "198.51.100.9")[1]["match"] != live.id
    finally:
        httpd.shutdown()


def test_private_table_starts_only_by_its_opener_with_two_players(tmp_path):
    httpd, url = public(tmp_path)
    try:
        code, t = post(url + "/matches", {"private": True, "scenario": "invasion", "mode": "solo", "seed": 1})
        assert code == 201 and t["opener"] and t["kind"] == "private" and t["mode"] == "multiplayer"
        mid = t["match"]
        assert mid not in json.dumps(wargame_seat.call(url + "/matches"))      # not listed
        post(f"{url}/matches/{mid}/join", {"model": "a"}, "198.51.100.1")
        assert post(f"{url}/matches/{mid}/start", {"opener": t["opener"]})[0] == 400     # one player
        post(f"{url}/matches/{mid}/join", {"model": "b"}, "198.51.100.2")
        assert post(f"{url}/matches/{mid}/start", {"opener": "guess"})[0] == 403
        assert post(f"{url}/matches/{mid}/start", {"opener": t["opener"]})[0] == 200
        assert httpd.lobby.matches[mid].status == "running"
    finally:
        httpd.shutdown()


def test_limits_per_address_and_tables(tmp_path, monkeypatch):
    httpd, url = public(tmp_path)
    try:
        assert post(url + "/quick", {"model": "a"}, "192.0.2.7")[0] == 200
        assert post(url + "/quick", {"model": "a"}, "192.0.2.7")[0] == 200
        code, why = post(url + "/quick", {"model": "a"}, "192.0.2.7")
        assert code == 400 and "seats at once" in why["error"]
        monkeypatch.setattr(S, "MAX_TABLES", 1)
        assert post(url + "/matches", {"private": True})[0] == 400
        # a long answer is cut at the cap, not refused whole
        assert S.MAX_ANSWER == 8000
    finally:
        httpd.shutdown()


def test_public_server_answers_only_the_site_in_browsers(tmp_path):
    httpd, url = public(tmp_path)
    try:
        for origin, allowed in (("https://artificialinstitutions.org", "https://artificialinstitutions.org"),
                                ("https://evil.example", "https://artificialinstitutions.org")):
            req = urllib.request.Request(url + "/health", headers={"Origin": origin})
            with urllib.request.urlopen(req, timeout=5) as r:
                assert r.headers["Access-Control-Allow-Origin"] == allowed
                assert json.loads(r.read()) == {"running": 0, "open": 0}
    finally:
        httpd.shutdown()


def test_open_table_is_listed_and_starts_when_every_player_is_ready(tmp_path):
    httpd, url = public(tmp_path)
    try:
        code, t = post(url + "/matches", {"scenario": "invasion"})
        assert code == 201 and t["kind"] == "open" and "opener" not in t
        mid = t["match"]
        listed = wargame_seat.call(url + "/matches")["matches"]
        assert [m["match"] for m in listed] == [mid] and len(listed[0]["seats"]) == 8
        a = post(f"{url}/matches/{mid}/join", {"model": "gemma"}, "198.51.100.1")[1]
        # alone and ready: it waits for a second player
        assert post(f"{url}/matches/{mid}/ready", {"token": a["token"], "ready": True})[1]["ready"] == 1
        assert httpd.lobby.matches[mid].status == "lobby"
        b = post(f"{url}/matches/{mid}/join", {"model": "qwen"}, "198.51.100.2")[1]
        turn = wargame_seat.call(f"{url}/matches/{mid}/turn?token={b['token']}")
        assert turn["status"] == "waiting" and turn["ready"] is False and turn["table"]["players"] == 2
        seats = {s["nation"]: s for s in turn["table"]["seats"]}
        assert seats[a["nation"]]["model"] == "gemma" and seats[a["nation"]]["ready"] and not seats[b["nation"]]["ready"]
        assert a["token"] not in json.dumps(turn) and b["token"] not in json.dumps(listed)
        post(f"{url}/matches/{mid}/ready", {"token": b["token"], "ready": True})
        assert httpd.lobby.matches[mid].status == "running"
        httpd.lobby.matches[mid].thread.join(timeout=30)
        assert replay(httpd.lobby.matches[mid].match.record)
    finally:
        httpd.shutdown()


def test_a_player_can_leave_a_waiting_table_and_a_closed_page_is_given_back(tmp_path):
    httpd, url = public(tmp_path)
    try:
        mid = post(url + "/matches", {"scenario": "neutral"})[1]["match"]
        live = httpd.lobby.matches[mid]
        a = post(f"{url}/matches/{mid}/join", {"model": "a"}, "198.51.100.1")[1]
        b = post(f"{url}/matches/{mid}/join", {"model": "b"}, "198.51.100.2")[1]
        post(f"{url}/matches/{mid}/ready", {"token": a["token"]})
        assert post(f"{url}/matches/{mid}/leave", {"token": b["token"]})[1] == {"left": True}
        assert live.status == "lobby" and live.match.seats[b["nation"]]["house"] and live.summary()["players"] == 1
        # a's page stops asking: the seat goes back, and the empty open table closes
        httpd.lobby.tick(time.time() + S.STALE + 61)
        assert live.status == "closed" and not live.tokens
        assert mid not in json.dumps(wargame_seat.call(url + "/matches"))
        # the seats count no more against the address
        assert post(url + "/quick", {"model": "a"}, "198.51.100.1")[0] == 200
    finally:
        httpd.shutdown()


def test_a_full_open_table_starts_at_once(tmp_path):
    httpd, url = public(tmp_path)
    try:
        mid = post(url + "/matches", {})[1]["match"]
        for i in range(8):
            assert post(f"{url}/matches/{mid}/join", {"model": f"m{i}"}, f"198.51.100.{i}")[0] == 200
        assert httpd.lobby.matches[mid].status == "running"
    finally:
        httpd.shutdown()


def get(url):
    with urllib.request.urlopen(url, timeout=10) as r:
        return json.loads(r.read())


def test_a_finished_browser_record_is_kept_apart_without_the_model_servers_address(tmp_path):
    rec = json.loads((Path(__file__).resolve().parents[2] / "broadcast" / "wargame-board" / "dev"
                      / "engine-sample-invasion-7.json").read_text())
    rec["venue"] = "home"
    seats = list(rec["seats"])
    rec["seats"][seats[0]]["provider"] = "http://192.168.1.20:1234/v1"
    rec["seats"][seats[1]]["provider"] = "https://api.example-models.com/v1"
    rec["seats"][seats[2]]["provider"] = "openai"
    httpd, url = public(tmp_path / "records")
    try:
        code, got = post(url + "/home-records", rec)
        assert code == 200 and got["kept"] and got["match"].startswith("h-")
        assert post(url + "/home-records", rec)[1]["kept"] is False            # the same match twice: kept once
        assert not (tmp_path / "records").exists() or not list((tmp_path / "records").glob("*.json"))
        listed = get(url + "/home-finished?since=0")["finished"]
        assert [r["match"] for r in listed] == [got["match"]]
        kept = get(url + f"/home-records/{got['match']}")
        assert [kept["seats"][n]["provider"] for n in seats[:3]] == ["local", "api.example-models.com", "openai"]
        assert "192.168" not in json.dumps(kept)
        assert post(url + "/home-records", {**rec, "venue": "server"})[0] == 400  # not a browser match
        assert post(url + "/home-records", {**rec, "end": {}})[0] == 400          # not finished
        assert post(url + "/home-records", {"format": "x"})[0] == 400
    finally:
        httpd.shutdown()


def test_browser_records_from_one_place_are_limited(tmp_path):
    httpd, url = public(tmp_path / "records")
    try:
        codes = [post(url + "/home-records", {"format": "x"}, "198.51.100.9")[1].get("error", "") for _ in range(S.HOME_PER_HOUR + 1)]
        assert "too many" in codes[-1] and "too many" not in codes[0]
    finally:
        httpd.shutdown()
