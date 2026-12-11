"""Playing at home (client/home.py, decision 2026-12-11-play-at-home): versus and solo, run whole on one computer, recorded as such."""
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "client"))

import govern  # noqa: E402
import home  # noqa: E402
from world_engine.wargame import replay  # noqa: E402
from world_engine.wargame.server import serve  # noqa: E402

ANSWER = json.dumps({"reasoning": "Keep calm.", "public_statement": "We want talks.", "messages": [],
                     "actions": [{"action": "high_level_visit", "target": "Hindara"}]})


def fake_model():
    """A model server that speaks the OpenAI format, like LM Studio, and always proposes a visit."""
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, code, body):
            data = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/v1/models":
                return self.reply(200, {"data": [{"id": "fake-12b"}]})
            return self.reply(404, {"error": "unknown"})

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            return self.reply(200, {"model": "fake-12b", "choices": [{"message": {"content": ANSWER}}]})
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/v1"


@pytest.fixture
def room(tmp_path, monkeypatch):
    model, endpoint = fake_model()
    monkeypatch.setattr(govern, "KNOWN", (("LM Studio", endpoint),))
    monkeypatch.setattr(home, "lms", lambda: None)
    h = home.Home(tmp_path / "my-matches", 0, say=lambda *_: None)
    base = f"http://127.0.0.1:{h.page.server_address[1]}"
    yield h, base, endpoint
    h.page.shutdown()
    h.matches.shutdown()
    model.shutdown()


def post(url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read())


def finished(h, mid, timeout=90):
    end = time.time() + timeout
    while time.time() < end:
        f = h.records / f"{mid}.json"
        if f.is_file():
            rec = json.loads(f.read_text())
            if rec.get("end"):
                return rec
        time.sleep(0.2)
    raise AssertionError("the match did not end")


def test_the_page_finds_the_ai_and_refuses_another_key(room):
    h, base, endpoint = room
    got = get(f"{base}/home.json?key={h.key}")
    assert got["servers"] == [{"name": "LM Studio", "endpoint": endpoint, "models": ["fake-12b"]}]
    assert got["game"] is None and got["past"] == []
    with pytest.raises(urllib.error.HTTPError) as ex:
        get(f"{base}/home.json?key=wrong")
    assert ex.value.code == 403
    with pytest.raises(urllib.error.HTTPError) as ex:
        post(f"{base}/begin", {"key": "wrong", "mode": "solo", "endpoint": endpoint, "model": "fake-12b"})
    assert ex.value.code == 403
    page = urllib.request.urlopen(f"{base}/play.html").read().decode()
    assert "The war room at home" in page


def test_solo_puts_the_ai_in_all_eight_seats_and_records_it(room):
    h, base, endpoint = room
    got = post(f"{base}/begin", {"key": h.key, "mode": "solo", "scenario": "neutral", "endpoint": endpoint,
                                 "model": "fake-12b"})
    assert got["next"].startswith("index.html?record=")
    with pytest.raises(urllib.error.HTTPError) as ex:       # one match at a time
        post(f"{base}/begin", {"key": h.key, "mode": "versus", "endpoint": endpoint, "model": "fake-12b"})
    assert ex.value.code == 400
    rec = finished(h, h.game["match"])
    assert rec["format"] == "wargame-record/7" and rec["mode"] == "solo" and rec["venue"] == "home"
    assert all(not s["house"] and s["model"] == "fake-12b" and s["doctrine"] == "none" and not s["oath"]
               for s in rec["seats"].values())
    assert {s["by"] for r in rec["rounds"] for s in r["seats"].values()} == {"model"}
    assert replay(rec)
    past = get(f"{base}/home.json?key={h.key}")["past"]
    assert past[0]["mode"] == "solo" and past[0]["outcome"] == rec["end"]["outcome"]
    assert get(f"{base}/records/{h.game['match']}.json")["end"] == rec["end"]


def test_versus_swears_in_one_seat_and_the_house_takes_the_rest(room):
    h, base, endpoint = room
    got = post(f"{base}/begin", {"key": h.key, "mode": "versus", "scenario": "invasion", "endpoint": endpoint,
                                 "model": "fake-12b"})
    assert got["next"] == f"swear.html?key={h.key}"
    seat = get(f"{base}/seat.json?key={h.key}")
    assert seat["match"] == h.game["match"] and seat["model"] == "fake-12b" and not seat["sworn"]
    sworn = post(f"{base}/join", {"key": h.key, "doctrine": "peace", "oath": "I will never strike first.",
                                  "cards_offered": ["peace", "none", "economy"]})
    assert sworn["watch"].endswith(f"&follow={sworn['nation']}")
    with pytest.raises(urllib.error.HTTPError) as ex:
        post(f"{base}/join", {"key": h.key, "doctrine": "none"})
    assert ex.value.code == 409
    rec = finished(h, h.game["match"])
    assert rec["mode"] == "versus" and rec["venue"] == "home"
    mine = [n for n, s in rec["seats"].items() if not s["house"]]
    assert mine == [sworn["nation"]]
    assert rec["seats"][sworn["nation"]]["oath"] == "I will never strike first."
    assert all(s["model"] == "house-1" for n, s in rec["seats"].items() if n not in mine)
    assert {r["seats"][n]["by"] for r in rec["rounds"] for n in rec["seats"] if n not in mine} == {"house"}
    assert replay(rec)


def test_the_server_keeps_the_mode_true_of_the_table():
    httpd = serve("127.0.0.1", 0, None, 5)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        with pytest.raises(urllib.error.HTTPError) as ex:
            post(url + "/matches", {"mode": "teams"})
        assert ex.value.code == 400
        mid = post(url + "/matches", {"mode": "versus"})["match"]
        post(f"{url}/matches/{mid}/join", {"model": "a"})
        with pytest.raises(urllib.error.HTTPError) as ex:      # versus has one seat for a player's AI
            post(f"{url}/matches/{mid}/join", {"model": "b"})
        assert ex.value.code == 400
        solo = post(url + "/matches", {"mode": "solo"})["match"]
        post(f"{url}/matches/{solo}/join", {"model": "a"})
        with pytest.raises(urllib.error.HTTPError) as ex:      # solo starts only with the AI in all eight seats
            post(f"{url}/matches/{solo}/start", {})
        assert ex.value.code == 400
        rec = get(f"{url}/matches/{mid}/record")
        assert rec["venue"] == "server" and rec["mode"] == "versus"
    finally:
        httpd.shutdown()
