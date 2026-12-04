"""The first-test kit: one decision without a match, watching a match as it runs, finding a model server on this
machine, and the launcher a player starts."""
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "client"), str(ROOT / "engine" / "scripts")]
import govern  # noqa: E402
import play  # noqa: E402
from world_engine import match as m  # noqa: E402
from world_engine.build import FIRST_YEAR, build_engine, build_world  # noqa: E402

TURN = json.dumps({"policies": [{"block": "health", "setting": 1}, {"block": "tax cut", "setting": 1}],
                   "statement": "More clinics."})
NOTHING = json.dumps({"policies": [], "statement": "The course holds."})


def schools(b, memory):
    if b["year"] == FIRST_YEAR:
        return {"policies": [{"block": "education", "setting": 1}], "statement": "Schools first."}


@pytest.fixture(scope="module")
def engine():
    return build_engine()


def ollama(replies):
    """A stand-in for Ollama on this machine. It answers the launcher's wake-up call with "ready" and each real
    question with the next reply, staying on the last one."""
    seen, asked = [], []

    class Handler(BaseHTTPRequestHandler):
        def reply(self, obj):
            body = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/api/version":
                self.reply({"version": "stand-in"})
            elif self.path == "/v1/models":
                self.reply({"data": [{"id": "stand-in"}]})
            else:
                self.send_error(404)

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/api/show":       # what the server says of the model
                return self.reply({"details": {"family": "stand-in", "parameter_size": "12B", "quantization_level": "Q4"}})
            seen.append((self.path, request))
            text = "ready"
            if any("BRIEFING" in x["content"] for x in request["messages"]):
                asked.append(1)
                text = replies[min(len(asked), len(replies)) - 1]
            if request.get("stream"):          # as Ollama streams: one JSON object a line, the counts on the last
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.end_headers()
                for i in range(0, len(text), 9):
                    self.wfile.write(json.dumps({"model": "stand-in", "message": {"content": text[i:i + 9]},
                                                 "done": False}).encode() + b"\n")
                self.wfile.write(json.dumps({"model": "stand-in", "message": {"content": ""}, "done": True,
                                             "prompt_eval_count": 4000, "eval_count": 90}).encode() + b"\n")
                return
            self.reply({"model": "stand-in", "message": {"content": text}, "prompt_eval_count": 4000, "eval_count": 90})

        def log_message(self, *args):
            pass

    govern._OLLAMA.clear()
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, seen, f"http://127.0.0.1:{server.server_port}/v1"


# --- one decision, no match -----------------------------------------------------------------------------------
def test_one_decision_is_recorded_without_a_match(engine):
    r = m.one_decision(m.Scripted("ITA", "schools", "Schools first.", schools), seed=7, engine=engine, repeats=2)
    assert r["format"] == "decision-1" and (r["country"], r["name"], r["year"]) == ("ITA", "Italy", FIRST_YEAR)
    assert r["seat"]["constitution"] == {"text": "Schools first.", "fingerprint": m.fingerprint("Schools first.")}
    first, again = r["answers"]
    assert first["status"] == "sent" and first["receipt"]["changed"][0]["block"] == "education"
    assert first == again                      # the same question, put to the same untouched world
    text = json.dumps(r["briefing"]).lower()   # what the government was shown: no score, no rules, no end
    assert "menu" not in r["briefing"] and "good life" not in text and "usual course" not in text and "2097" not in text


def test_one_decision_keeps_an_answer_that_is_no_turn(engine):
    class Unreadable(m.Seat):
        def decide(self, briefing, constitution):
            return m.Answer(None, "invalid", "I think we should...", "no JSON object found")

    a = m.one_decision(Unreadable("ITA", "Anything."), engine=engine)["answers"][0]
    assert (a["status"], a["raw"], a["receipt"]) == ("invalid", "I think we should...", None)
    with pytest.raises(ValueError):
        m.one_decision(m.Seat("XXX", "Anything."), engine=engine)


# --- watching ---------------------------------------------------------------------------------------------------
def test_watching_a_match_does_not_change_it(engine):
    seen = []
    watched = m.play([m.Scripted("ITA", "schools", "Schools first.", schools)], seed=7, engine=engine, watch=seen.append)
    plain = m.play([m.Scripted("ITA", "schools", "Schools first.", schools)], seed=7, engine=engine)
    assert json.dumps(watched, sort_keys=True) == json.dumps(plain, sort_keys=True)
    asking = [s for s in seen if s["asking"]]
    assert len(asking) == len(watched["turns"]) and sum(1 for s in seen if s["convention"]) == 3
    assert sum(1 for s in seen if not s["asking"] and not s["convention"]) == 72
    assert seen[0]["done"] == 0 and seen[0]["standing"] is None
    last = seen[-1]
    assert last["done"] == last["of"] == 72 and last["events"] == watched["events"]
    assert last["standing"]["seats"]["ITA"]["gain"] == watched["result"]["seats"]["ITA"]["gain"]


# --- the model server ---------------------------------------------------------------------------------------------
def test_ollama_is_asked_through_its_own_interface_with_a_context_length(engine):
    server, seen, url = ollama([TURN])
    try:
        assert govern.is_ollama(url) and govern.models(url) == ["stand-in"]
        world = build_world(seed=5, engine=engine, keep_snapshots=False)
        b = m.briefing.build(world, "ITA", m.country_names(), {}, None, None, None)
        r = govern.decide(url, "stand-in", "Health first.", b, context=12000)
        assert r["status"] == "sent" and (r["meta"]["interface"], r["meta"]["context"]) == ("ollama", 12000)
        path, request = seen[-1]
        assert path == "/api/chat" and request["options"] == {"num_ctx": 12000, "temperature": govern.TEMPERATURE, "num_predict": govern.MAX_TOKENS} and request["stream"] is False
        full = govern.decide(url, "stand-in", "Health first.", b, context=4000)   # the server reports 4,000 tokens read
        assert "filled the whole context" in full["meta"]["warning"]
    finally:
        server.shutdown()
    govern._OLLAMA.clear()
    assert not govern.is_ollama("http://127.0.0.1:9/v1")
    with pytest.raises(OSError):
        govern.models("http://127.0.0.1:9/v1", timeout=1)


# --- the launcher ---------------------------------------------------------------------------------------------------
def test_the_launcher_plays_day_one_and_a_match_alone(tmp_path):
    server, seen, url = ollama([TURN, "No turn here.", "Still none.", NOTHING])
    text = tmp_path / "my-constitution.txt"
    common = ["--endpoint", url, "--constitution", str(text), "--no-page", "--no-pause"]
    try:
        assert play.main(["first", "--country", "italy", "--out", str(tmp_path / "one"), *common]) == 0
        assert text.read_text() == play.STARTER.read_text()        # no file was there, so the starter was written
        one = json.loads((tmp_path / "one" / "decision.json").read_text())
        live = json.loads((tmp_path / "one" / "live.json").read_text())
        assert one["format"] == "decision-1" and one["answers"][0]["status"] == "sent"
        assert one["seat"]["declared"]["client"] == govern.VERSION
        assert (live["format"], live["mode"], live["state"]) == ("live-1", "first", "finished")
        assert live["answers"][0]["policies"][0] == {"block": "health", "name": "Health spending", "setting": 1,
                                                     "unit": "% of GDP", "target": None}
        assert "tax cut" in live["answers"][0]["receipt"]["refused"][0]["reason"]

        assert play.main(["solo", "--country", "ITA", "--out", str(tmp_path / "solo"), *common]) == 0
        record = json.loads((tmp_path / "solo" / "match.json").read_text())
        live = json.loads((tmp_path / "solo" / "live.json").read_text())
        assert record["format"] == "match-7" and list(record["seats"]) == ["ITA"]
        assert [t["status"] for t in record["turns"]][:2] == ["invalid", "sent"]
        assert (live["state"], live["files"]["replays"]) == ("finished", True)
        assert live["result"]["seats"]["ITA"] == record["result"]["seats"]["ITA"]
        assert len(live["series"]["ITA"]["good"]) == 73 and live["turns"][0]["status"] == "invalid"
        assert all(e["type"] != "decision" for e in live["events"])
        assert "Italy" in (tmp_path / "solo" / "sheet.md").read_text()
        assert all(request["options"]["num_ctx"] == govern.CONTEXT for _, request in seen)
    finally:
        server.shutdown()


def test_the_launcher_seats_several_governments_at_one_table(tmp_path):
    server, _, url = ollama([NOTHING])
    (tmp_path / "a.txt").write_text("Health first.")
    (tmp_path / "b.txt").write_text("Change nothing.")
    try:
        code = play.main(["table", "--seat", f"ITA={tmp_path / 'a.txt'}", "--seat", f"spain={tmp_path / 'b.txt'}@stand-in",
                          "--endpoint", url, "--out", str(tmp_path / "t"), "--no-page", "--no-pause"])
        record = json.loads((tmp_path / "t" / "match.json").read_text())
        assert code == 0 and sorted(record["seats"]) == ["ESP", "ITA"]
        assert record["seats"]["ESP"]["constitutions"][0]["text"] == "Change nothing."
        assert play.main(["table", "--seat", "ITA", "--endpoint", url, "--no-page"]) == 2    # a seat needs a file
    finally:
        server.shutdown()


def test_the_launcher_says_what_is_missing(tmp_path, capsys):
    govern._OLLAMA.clear()
    code = play.main(["first", "--endpoint", "http://127.0.0.1:9/v1", "--constitution", str(tmp_path / "c.txt"), "--no-page"])
    assert code == 2 and "No model server answers" in capsys.readouterr().err
    server, _, url = ollama([NOTHING])
    try:
        assert play.main(["first", "--country", "Atlantis", "--endpoint", url, "--constitution", str(tmp_path / "c.txt"),
                          "--no-page"]) == 2
        assert "No country called 'Atlantis'" in capsys.readouterr().err
    finally:
        server.shutdown()


def test_the_watch_page_is_served_to_this_machine_only_and_loads_nothing_from_outside(tmp_path):
    (tmp_path / "live.json").write_text('{"format": "live-1"}')
    (tmp_path / "secret.txt").write_text("not for the page")
    server = play.serve(tmp_path, 8791)
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}"
        assert server.server_address[0] == "127.0.0.1"
        page = urllib.request.urlopen(base + "/").read().decode()
        assert "Acta Diurna" in page
        assert json.loads(urllib.request.urlopen(base + "/live.json?1").read()) == {"format": "live-1"}
        for path in ("/secret.txt", "/../client/govern.py", "/match.json"):
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(base + path)
    finally:
        server.shutdown()
    # one address is named in words for the player to visit (a parliament's site); nothing is loaded from it
    assert set(re.findall(r"https?://[^\"')\s,]+", play.PAGE.read_text())) == {"http://www.w3.org/2000/svg", "https://www.senato.it"}


def failing(status, body):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_error(404)

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            real = any("BRIEFING" in x["content"] for x in request["messages"])
            out = body if real else json.dumps({"choices": [{"message": {"content": "ready"}}], "model": "big"}).encode()
            self.send_response(status if real else 200)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *args):
            pass

    govern._OLLAMA.clear()
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/v1"


def test_a_server_error_is_shown_in_the_server_s_own_words(tmp_path, capsys, engine):
    said = "Error in iterating prediction stream: [METAL] Command buffer execution failed: Insufficient Memory (00000008:kIOGPUCommandBufferCallbackErrorOutOfMemory)"
    world = build_world(seed=5, engine=engine, keep_snapshots=False)
    b = m.briefing.build(world, "ITA", m.country_names(), {}, None, None, None)
    server, url = failing(400, json.dumps({"error": {"message": said}}).encode())
    try:
        r = govern.decide(url, "big", "Health first.", b)
        assert r["status"] == "missed" and r["meta"]["out_of_memory"] and r["meta"]["server_error"] == said
        assert r["note"].startswith("The model ran out of memory") and said in r["note"]
        (tmp_path / "c.txt").write_text("Health first.")
        for mode in ("first", "solo"):      # the launcher stops at once and says why, instead of twelve missed turns
            code = play.main([mode, "--model", "big", "--endpoint", url, "--constitution", str(tmp_path / "c.txt"),
                              "--out", str(tmp_path / mode), "--no-page", "--no-pause"])
            err = capsys.readouterr().err
            assert code == 2 and "ran out of memory" in err and "kIOGPUCommandBufferCallbackErrorOutOfMemory" in err
            assert not (tmp_path / mode / "match.json").exists()
    finally:
        server.shutdown()
    server, url = failing(400, b"context length exceeded: 5200 > 4096")
    try:
        r = govern.decide(url, "big", "Health first.", b)
        assert not r["meta"]["out_of_memory"]
        assert r["note"] == "The model server answered with error 400. The server said: context length exceeded: 5200 > 4096"
    finally:
        server.shutdown()


def test_the_client_keeps_reasoning_for_the_player_and_out_of_the_turn(engine):
    answer = ('<think>Debt first.</think>```json\n{"reasoning": "Debt is at 137%, so I spend little.",\n "policies": '
              '[{"block": "health", "setting": 1,},],\n "statement": "More clinics.",}\n```')
    server, seen, url = ollama([answer])
    try:
        world = build_world(seed=5, engine=engine, keep_snapshots=False)
        b = m.briefing.build(world, "ITA", m.country_names(), {}, None, None, None)
        r = govern.decide(url, "stand-in", "Health first.", b)
    finally:
        server.shutdown()
    assert r["status"] == "sent" and r["meta"]["attempts"] == 1          # commas before a bracket cost no second question
    assert r["turn"] == {"policies": [{"block": "health", "setting": 1}], "statement": "More clinics."}
    assert r["meta"]["reasoning"] == "Debt is at 137%, so I spend little." and r["meta"]["thinking"] == "Debt first."
    assert "commas" in r["meta"]["repaired"] and r["raw"] == answer      # the words as they came are kept untouched
    assert '"reasoning"' in govern.INSTRUCTIONS and "Other governments never see this" in govern.INSTRUCTIONS
    seat = m.Seat("ITA", "x")
    seat.decide = lambda briefing, constitution: m.Answer(r["turn"], r["status"], r["raw"], r["note"], r["meta"])
    rec = m.one_decision(seat, engine=engine)
    assert rec["answers"][0]["meta"]["reasoning"].startswith("Debt is at 137%")
    assert "reasoning" not in json.dumps(rec["briefing"])
    shown = play._answer(rec["answers"][0], rec["blocks"])
    assert shown["reasoning"].startswith("Debt is at 137%") and shown["thinking"] == "Debt first."


def test_embedding_models_are_not_offered_as_governments():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"data": [{"id": "gemma-4-12b-it-mlx"}, {"id": "text-embedding-nomic-embed-text-v1.5"}],
                               "error": "Unexpected endpoint"} if self.path != "/api/version" else {"error": "Unexpected endpoint"}).encode()
            self.send_response(200)                      # LM Studio answers 200 to an address it does not know
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    govern._OLLAMA.clear()
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/v1"
        assert govern.models(url) == ["gemma-4-12b-it-mlx"] and not govern.is_ollama(url)
    finally:
        server.shutdown()


def test_the_app_plays_a_game_from_the_page_s_requests(tmp_path):
    """The game in a browser: what the page asks of the app on this machine, without a browser."""
    import app

    model, _, url = ollama([TURN, NOTHING])
    game = app.Game(tmp_path / "matches", tmp_path / "my-constitution.txt")
    (tmp_path / "matches").mkdir()
    server = app.serve(game, 8811)
    base = f"http://127.0.0.1:{server.server_address[1]}"

    def get(path):
        return json.loads(urllib.request.urlopen(base + path).read())

    def post(path, body, **headers):
        request = urllib.request.Request(base + path, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
        return json.loads(urllib.request.urlopen(request).read())

    try:
        for _ in range(200):
            if get("/api/state")["ready"]:
                break
            threading.Event().wait(0.1)
        state = get("/api/state")
        assert len(state["countries"]) > 150 and state["constitution"] == "" and not state["running"]   # no starter stands in
        families = [f for step in state["guide"]["steps"] for f in step["families"]]
        assert state["profiles"]["version"] == "profile-3" and state["cut"]["version"] == "cut-2"
        library = state["constitutions"]["texts"]
        assert len(library) == 195 and "CC BY-NC 3.0" in state["constitutions"]["licence"]
        italy_s = next(t for t in library if t["country"] == "ITA")
        text = urllib.request.urlopen(base + "/api/constitution?id=" + italy_s["id"]).read()
        import hashlib
        assert hashlib.sha256(text).hexdigest() == italy_s["sha256"] and b"Italy is a democratic Republic" in text
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(base + "/api/constitution?id=../index")
        assert state["guide"]["version"] == "guide-2" and len(families) == 17 and len({f["id"] for f in families}) == 17
        assert all(len(f["examples"]) >= 2 and f["ask"].endswith("?") and f["article"] for f in families)
        italy = next(c for c in state["countries"] if c["code"] == "ITA")
        assert italy["name"] == "Italy" and italy["public_debt_percent_of_gdp"] > 100
        assert b"Take a country" in urllib.request.urlopen(base + "/").read()
        check = urllib.request.urlopen(base + "/connect").read().decode()      # the connection check, served beside it
        assert "Connection check" in check and "Enable CORS" in check and "OLLAMA_ORIGINS" in check
        assert set(re.findall(r"https?://[^\"')\s]+", check)) == {"http://localhost:1234", "http://localhost:11434",
                                                                  "http://localhost:8080"}

        with pytest.raises(urllib.error.HTTPError) as refused:           # another website may not start a game
            post("/api/start", {}, Origin="http://elsewhere.example")
        assert refused.value.code == 403
        with pytest.raises(urllib.error.HTTPError) as empty:
            post("/api/start", {"mode": "solo", "model": "stand-in", "endpoint": url, "seats": [{"country": "ITA", "constitution": " "}]})
        assert "empty" in json.loads(empty.value.read())["error"]

        how = {"version": "guide-2", "answers": {"aim": {"text": "Health first.", "started_from_example": None}},
               "text_changed_after": False}
        started = post("/api/start", {"mode": "solo", "model": "stand-in", "endpoint": url, "seed": 7, "wait": True,
                                      "seats": [{"country": "Italy", "constitution": "Health first.", "guide": how}]})
        revised = 0
        patience = time.monotonic() + 600                    # a slow machine plays the same match, only later
        while time.monotonic() < patience:
            live = get("/api/live")
            if live["state"] == "convention" and live.get("waiting") and live["convention"] > revised:
                assert live["texts"]["ITA"].strip() == ("Health first." if revised == 0 else "Debt first.")
                post("/api/continue", {"constitutions": {"ITA": "Debt first."}})
                revised = live["convention"]
            if live["state"] in ("finished", "stopped"):
                break
            threading.Event().wait(0.05)
        assert live["state"] == "finished" and revised == 3 and live["result"]["world"]["counts"] is False
        record = json.loads((tmp_path / "matches" / started["id"] / "match.json").read_text())
        assert [v["text"].strip() for v in record["seats"]["ITA"]["constitutions"]] == ["Health first.", "Debt first."]
        assert (tmp_path / "my-constitution.txt").read_text().strip() == "Health first."
        # how the text was written is kept beside the match and named in the record
        assert json.loads((tmp_path / "matches" / started["id"] / "constitution-ITA.guide.json").read_text()) == how
        declared = record["seats"]["ITA"]["declared"]
        assert declared["constitution_written_with"] == "guide-2" and declared["server_says"]["server"] == "ollama"
        listed = get("/api/state")["matches"]
        assert listed[0]["id"] == started["id"] and listed[0]["result"]["Italy"]["outcome"] in ("won", "level", "lost")
        assert get(f"/api/live?id={started['id']}")["state"] == "finished"

        # the monitor: what the model wrote, as it wrote it, and what it was asked
        shown = get("/api/monitor")
        last = record["turns"][-1]
        assert shown["id"] == len(record["turns"]) and shown["status"] == "sent" and shown["name"] == "Italy"
        assert shown["answer"] == last["raw"] and shown["year"] == last["year"] and shown["thinking"] == ""
        rest = get(f"/api/monitor?id={shown['id']}&t=0&a=10")       # a page that holds the first ten characters
        assert rest["answer"] == last["raw"][10:] and rest["from"] == [0, 10]
        assert get("/api/monitor?id=1&a=10")["answer"] == last["raw"]   # it holds another answer: everything again
        question = urllib.request.urlopen(base + "/api/question").read().decode()
        assert "CONSTITUTION\nDebt first." in question and "BRIEFING for" in question
        assert live["turns"][-1]["raw"] == last["raw"] and last["meta"]["streamed"] is True
        for bad in ("/api/live?id=..", "/api/file?id=..&name=match.json", f"/api/file?id={started['id']}&name=../x"):
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(base + bad)
    finally:
        server.shutdown()
        model.shutdown()


# --- the monitor: the model's words as it writes them -------------------------------------------------------------
def openai_server(chunks=None, refuses_streaming=False):
    """A stand-in for a server that speaks the OpenAI format, as LM Studio does. It streams `chunks`, a list of
    ("thinking" or "answer", text), as server-sent events; or it refuses to stream and answers the plain way."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_error(404)

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen.append(request)
            whole = "".join(text for kind, text in chunks if kind == "answer")
            if request.get("stream") and refuses_streaming:
                body = json.dumps({"error": {"message": "stream is not supported"}}).encode()
                self.send_response(400)
            elif request.get("stream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                self.wfile.write(b": keep-alive\n\n")
                for kind, text in chunks:
                    delta = {"reasoning_content": text} if kind == "thinking" else {"content": text}
                    self.wfile.write(b"data: " + json.dumps({"model": "stand-in", "choices": [{"delta": delta}]}).encode() + b"\n\n")
                self.wfile.write(b'data: {"choices": [], "usage": {"prompt_tokens": 3900, "completion_tokens": 40}}\n\n')
                self.wfile.write(b"data: [DONE]\n\n")
                return
            else:
                body = json.dumps({"model": "stand-in", "choices": [{"message": {"content": whole}}],
                                   "usage": {"prompt_tokens": 3900}}).encode()
                self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    govern._OLLAMA.clear()
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, seen, f"http://127.0.0.1:{server.server_port}/v1"


def test_the_client_shows_a_model_s_words_as_it_writes_them(engine):
    briefing = m.one_decision(m.Scripted("ITA", "schools", "Schools first.", schools), engine=engine)["briefing"]
    briefing = {**briefing, "menu": []}
    chunks = [("thinking", "Debt is high. "), ("thinking", "Health comes first."), ("answer", TURN[:20]), ("answer", TURN[20:])]

    server, seen, url = openai_server(chunks)                       # the OpenAI format, thinking beside the answer
    try:
        heard = []
        r = govern.decide(url, "stand-in", "Health first.", briefing, on_text=lambda kind, text: heard.append((kind, text)))
        plain = govern.decide(url, "stand-in", "Health first.", briefing)
    finally:
        server.shutdown()
    assert heard == [("start", "1"), *chunks]
    assert r["status"] == "sent" and r["raw"] == TURN and r["meta"]["thinking"] == "Debt is high. Health comes first."
    assert r["meta"]["streamed"] is True and r["meta"]["usage"]["prompt_tokens"] == 3900
    assert seen[0]["stream"] is True and seen[1]["stream"] is False
    assert (plain["turn"], plain["raw"]) == (r["turn"], r["raw"])    # watching changes nothing in what is decided

    server, seen, url = ollama([TURN])                               # Ollama's own format
    try:
        heard = []
        r = govern.decide(url, "stand-in", "Health first.", briefing, on_text=lambda kind, text: heard.append((kind, text)))
    finally:
        server.shutdown()
    assert heard[0] == ("start", "1") and len(heard) > 3 and "".join(t for k, t in heard[1:] if k == "answer") == TURN
    assert r["status"] == "sent" and r["meta"]["interface"] == "ollama" and r["meta"]["usage"]["prompt_tokens"] == 4000
    assert seen[-1][1]["stream"] is True and seen[-1][1]["options"]["num_ctx"] == govern.CONTEXT

    server, seen, url = openai_server([("answer", TURN)], refuses_streaming=True)   # a server that cannot stream
    try:
        heard = []
        r = govern.decide(url, "stand-in", "Health first.", briefing, on_text=lambda kind, text: heard.append((kind, text)))
    finally:
        server.shutdown()
    assert r["status"] == "sent" and heard == [("start", "1"), ("start", "1"), ("answer", TURN)]
    assert [x["stream"] for x in seen] == [True, False] and "streamed" not in r["meta"]


def test_the_monitor_gives_a_page_only_what_is_new():
    screen = play.Monitor()
    assert screen.read() == {"id": 0}
    screen.begin("ITA", "Italy", "stand-in", 2030, [{"role": "system", "content": "Govern."}, {"role": "user", "content": "BRIEFING"}])
    assert screen.read()["writing"] is False and screen.question == "[system]\nGovern.\n\n[user]\nBRIEFING"
    for kind, text in (("start", "1"), ("thinking", "Hm. "), ("answer", "{"), ("answer", "}")):
        screen.feed(kind, text)
    first = screen.read()
    assert (first["id"], first["thinking"], first["answer"], first["status"], first["writing"]) == (1, "Hm. ", "{}", None, True)
    assert screen.read(1, 4, 1)["answer"] == "}" and screen.read(1, 4, 1)["thinking"] == ""
    screen.feed("start", "2")                                        # asked again: the page starts a clean sheet
    screen.feed("answer", "{\"policies\": []}")
    again = screen.read(1, 4, 2)
    assert (again["id"], again["attempt"], again["answer"], again["from"]) == (2, 2, "{\"policies\": []}", [0, 0])
    screen.end("sent")
    assert screen.read(2)["status"] == "sent"
    screen.clear()
    assert screen.read(2) == {"id": 0}


def test_an_answer_that_could_not_be_read_is_kept_and_the_server_s_word_on_the_model(engine):
    briefing = {**m.one_decision(m.Scripted("ITA", "schools", "Schools first.", schools), engine=engine)["briefing"], "menu": []}
    server, _, url = ollama(["I would raise health spending.", TURN])
    try:
        r = govern.decide(url, "stand-in", "Health first.", briefing)
        said = govern.describe(url, "stand-in")
    finally:
        server.shutdown()
    assert r["status"] == "sent" and r["meta"]["attempts"] == 2
    assert [x["raw"] for x in r["meta"]["unread_answers"]] == ["I would raise health spending."]
    assert said == {"family": "stand-in", "parameter_size": "12B", "quantization_level": "Q4", "server": "ollama"}
    assert govern.describe("http://127.0.0.1:9/v1", "nothing-there") == {}       # a silent server changes nothing


def test_the_two_other_ways_to_a_constitution_are_even_handed_and_open():
    """A profile of political currents and a real constitution cut by one rule (decision 148)."""
    profiles = json.loads((ROOT / "client" / "constitution-profiles.json").read_text())
    currents = [c["id"] for c in profiles["currents"]]
    assert profiles["version"] == "profile-3" and len(currents) == 11 and len(profiles["fields"]) == 7
    # currents a player recognises on every continent (the owner, 3 December: "in Asia christian democracy is not a thing")
    assert "christian_democratic" not in currents and {"faith_community", "developmental", "religious_law", "populist", "free_market"} <= set(currents)
    assert all(c["label"] and c["about"] and c["found"] for c in profiles["currents"])
    # the basis says what is measured (groups of parties worldwide in V-Party) and what is still the project's draft
    assert "V-Party" in profiles["basis"] and "remain the project's draft" in profiles["basis"] and len(profiles["rules"]) == 6
    assert "955 parties in 165 countries" in profiles["basis"] and "the names are the project's reading" in profiles["basis"]
    measured = (ROOT / "science" / "data" / "party_families.csv").read_text().splitlines()
    assert len(measured) == 9 and measured[0].startswith("family,parlgov_code,parties,countries,economy_right")
    world = (ROOT / "science" / "data" / "party_currents.csv").read_text().splitlines()
    assert len(world) == 11 and world[0].startswith("current,parties,countries,likeness,share_of_eastern_europe_central_asia")
    assert {line.split(",")[0] for line in world[1:]} == set(currents) - {"ecological"}        # the Green current is measured in the other file
    assert all(c["aim"].startswith("The government exists") and c["doubt"].startswith("Where this text is silent") for c in profiles["currents"])
    for field in profiles["fields"]:      # no current is silent where another speaks, and none is given more room
        assert list(field["articles"]) == currents
        words = [len(a["text"].split()) for a in field["articles"].values()]
        assert max(words) <= 2 * min(words) and all(a["goal"] for a in field["articles"].values())
    cut = json.loads((ROOT / "client" / "constitution-cut.json").read_text())
    assert cut["version"] == "cut-2" and cut["limit_characters"] <= 20_000 and len(cut["rule"]) == 5
    sheet = {"elections", "courts", "press and speech", "rights", "groups", "public money", "property and the economy",
             "war and peace", "emergency", "amendment"}        # part 1 of the research session's sheet
    assert set(cut["families"]) == sheet and all(len(w) >= 2 for w in cut["families"].values())
    page = play.PAGE.read_text()
    assert "By political current" in page and "A real constitution" in page and "word for word" in page
    # the currents come first and writing it yourself last (decision 163)
    assert page.index('["profile", "By political current"') < page.index('["real", "A real constitution"') < page.index('["questions", "Write it yourself"')
    assert 'const FIRST_WAY = "profile"' in page


def test_the_library_of_real_constitutions_is_whole_and_says_where_it_is_from():
    import hashlib
    folder = ROOT / "client" / "constitutions"
    index = json.loads((folder / "index.json").read_text())
    names = m.country_names()
    files = {p.stem for p in (folder / "texts").glob("*.txt")}
    assert {t["id"] for t in index["texts"]} == files and len(files) == 195
    for t in index["texts"]:                # every text is the file it says it is, and belongs to a known country or none
        assert hashlib.sha256((folder / "texts" / f"{t['id']}.txt").read_bytes()).hexdigest() == t["sha256"]
        assert t["country"] is None or t["country"] in names
    on_board = [t["country"] for t in index["texts"] if t["country"]]
    assert len(on_board) == len(set(on_board)) == 194
    readme = (folder / "README.md").read_text()
    assert "Creative Commons Attribution-Non Commercial 3.0" in readme and "67ec302" in readme and "Elkins" in readme
    # texts with no condition on their use: written in English, or translated by the project from the official text
    assert sum(1 for t in index["texts"] if t["english"] == "original") == 55
    own = [t for t in index["texts"] if t.get("own")]
    assert [t["country"] for t in own] == ["DEU"]
    mine = folder / "own" / f"{own[0]['own']['file']}.txt"
    assert hashlib.sha256(mine.read_bytes()).hexdigest() == own[0]["own"]["sha256"]
    text, original = mine.read_text(), (folder / "originals" / "German_Federal_Republic.de.md").read_text()
    assert all(f"\nArt {a}\n" in text and f"### Art {a}\n" in original for a in own[0]["own"]["articles"])
    assert "Human dignity is inviolable" in text and "Not an official translation" in text and len(text) < 20_000
    # summaries in the project's own words: said to be summaries, covering every family, with article numbers
    short = [t for t in index["texts"] if t.get("digest")]
    assert len(short) == 139 and {"ITA", "CHN", "GBR", "BRA"} <= {t["country"] for t in short}
    assert all(t.get("english") == "original" or t.get("own") or t.get("digest") for t in index["texts"])   # no text without a free form
    how = index["summary_method"]    # the page tells how a summary was made, its limits, and whether it has had a second reading
    assert how["version"] and len(how["paragraphs"]) == 4 and how["second_reading"] and "summary_method" in (ROOT / "client" / "watch" / "index.html").read_text()
    for t in short:
        d = (folder / "digests" / f"{t['id']}.txt").read_text()
        assert hashlib.sha256(d.encode()).hexdigest() == t["digest"]["sha256"] and 300 < len(d.split()) < 800
        assert "not the text of the constitution" in d
        for family in ("Elections.", "Courts.", "Press and speech.", "Rights.", "Groups.", "Public money.",
                       "Property and the economy.", "War and peace.", "Emergency.", "Amendment."):
            assert f"\n{family} " in d, (t["id"], family)


def test_a_match_can_be_played_with_no_constitution_and_each_match_gets_a_new_world():
    """Decisions 173 and 174."""
    none = json.loads((ROOT / "client" / "no-constitution.json").read_text())
    text = none["text"].lower()
    assert none["version"] == "none-1" and text.startswith("no constitution")
    # the standard text names no aim and no value: each of these words would be a constitution of one line
    assert not any(w in text for w in ("good", "best", "well", "people", "wise", "prosper", "welfare", "happy", "just", "fair"))
    page = (ROOT / "client" / "watch" / "index.html").read_text()
    assert '["none", "No constitution"' in page and "none: unwritten" in page
    assert page.index('["questions", "Write it yourself"') < page.index('["none", "No constitution"')
    assert "seed: newWorld()" in page and "Play this world again" in page and "seed: 2026" not in page
    app = (ROOT / "client" / "app.py").read_text()
    assert 'secrets.randbelow(999_999)' in app and '"none": json.loads(NONE.read_text())' in app


def test_the_design_session_s_screens_open_with_the_match_just_played(tmp_path):
    """The globe and the newspaper are the design session's own pages; the game fills them with this match."""
    import app
    import screens

    model, seen, url = ollama([TURN, NOTHING])
    game = app.Game(tmp_path / "matches", tmp_path / "my-constitution.txt")
    (tmp_path / "matches").mkdir()
    server = app.serve(game, 8851)
    base = f"http://127.0.0.1:{server.server_address[1]}"

    def get(path, **headers):
        return urllib.request.urlopen(urllib.request.Request(base + path, headers=headers))

    try:
        patience = time.monotonic() + 60
        while not json.loads(get("/api/state").read())["ready"] and time.monotonic() < patience:
            threading.Event().wait(0.1)
        ask = {"mode": "solo", "model": "stand-in", "endpoint": url, "seed": 4, "wait": False,
               "seats": [{"country": "Iran", "constitution": "Health first."}]}
        request = urllib.request.Request(base + "/api/start", json.dumps(ask).encode(), {"Content-Type": "application/json"})
        which = json.loads(urllib.request.urlopen(request).read())["id"]
        patience = time.monotonic() + 600
        while json.loads(get("/api/live").read())["state"] not in ("finished", "stopped") and time.monotonic() < patience:
            threading.Event().wait(0.1)
        live = json.loads(get("/api/live").read())
        assert live["id"] == which and not (tmp_path / "matches" / which / "match-so-far.json").exists()   # gone with the record
        assert {"id", "act"} <= set(live["events"][0]) and "events" in live["paper"][0]["articles"][0]
        # while a match runs the globe reads the match so far; before the first year, that year twice
        record = json.loads((tmp_path / "matches" / which / "match.json").read_text())
        early = tmp_path / "matches" / "early"
        early.mkdir()
        (early / "match-so-far.json").write_text(json.dumps({
            **record, "so_far": True, "result": None, "turns": [], "events": [], "elsewhere": [], "paper": [],
            "series": {c: {k: v[:1] for k, v in s.items()} for c, s in record["series"].items()},
            "world": {k: [] for k in record["world"]},
            "countries": {k: v if k in ("codes", "names") else v[:1] for k, v in record["countries"].items()}}))
        first = json.loads(get("/screen/globe/early/data.js").read().decode().removeprefix("window.MATCH = ").rstrip().removesuffix(";"))
        assert first["running"] and first["result"]["none_yet"] and (first["rules"]["years"], first["rules"]["after"]) == (1, 0)
        assert len(first["series"]["IRN"]["gdp"]) == 2
        for kind, name in (("globe", "MATCH"), ("paper", "DATA")):
            page = get(f"/screen/{kind}/{which}/index.html").read()
            assert b'src="data.js"' in page                                   # the study's own page, unchanged
            text = get(f"/screen/{kind}/{which}/data.js").read().decode()
            assert text.startswith(f"window.{name} = ")
            made = json.loads(text.removeprefix(f"window.{name} = ").rstrip().removesuffix(";"))
            assert made["names"] == {"IRN": "Iran"} and made["seed"] == 4 and made["format"] == "match-7"
        assert "IRN" in made["world"]["codes"] and made["paper"][0]["articles"]
        globe = json.loads(get(f"/screen/globe/{which}/data.js").read().decode().removeprefix("window.MATCH = ").rstrip().removesuffix(";"))
        assert len(globe["shapes"]) > 150 and "IRN" in globe["shapes"] and "IRN" in globe["centre"]   # every country has its outline
        # a film is served in parts, as a browser asks for it; a film of another study is found
        part = get(f"/screen/globe/{which}/films/pov_lights.mp4", Range="bytes=0-99")
        assert part.status == 206 and len(part.read()) == 100 and part.headers["Content-Range"].startswith("bytes 0-99/")
        assert screens.file("paper", "films/btw_aid.mp4").name == "07-aid.mp4"
        for bad in (f"/screen/globe/{which}/../../../client/app.py", f"/screen/globe/../index.html", f"/screen/other/{which}/index.html",
                    f"/screen/globe/{which}/src/prepare.py", "/screen/globe/nothing-here/data.js"):
            with pytest.raises(urllib.error.HTTPError):
                get(bad)
    finally:
        server.shutdown()
        model.shutdown()


def test_the_page_s_script_is_sound():
    """A page that does not parse shows nothing at all, and no other test opens it in a browser."""
    import shutil
    import subprocess

    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    for page in (ROOT / "client" / "watch" / "index.html", ROOT / "client" / "connect" / "index.html"):
        for k, script in enumerate(re.findall(r"<script>(.*?)</script>", page.read_text(), re.S)):
            done = subprocess.run([node, "--check", "-"], input=script, capture_output=True, text=True)
            assert done.returncode == 0, f"{page.name}, script {k + 1}: {done.stderr[:400]}"
