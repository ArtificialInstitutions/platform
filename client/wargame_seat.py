"""Take a seat in a live wargame match with your own AI.

    python3 client/wargame_seat.py --server http://localhost:8765 --match m-1a2b3c4d \
        --endpoint http://localhost:11434/v1 --model gemma3:12b --doctrine none [--oath "..."]

Your key and your model stay on this computer: this script fetches each day's briefing from the match server,
asks your AI here, and sends back only its answer. Standard library only.

Many seats on one computer (LM Studio): give each seat its own slot and enough context, for example
    lms load <model> --parallel 8 -c 32768
Eight slots sharing a 16k context made answers pass the 300 s deadline by day 8.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import govern  # noqa: E402

MAX_TOKENS = 700   # an answer is about 250 tokens; at 8.5 tokens a second a 1,500-token cap let a rambling answer
#                    run three minutes. The gate closes JSON cut off at the cap.
DOCTRINES = ("none", "deterrence", "peace", "allies", "economy", "opportunist")
# The one line at join (decision 192). Point it at the site's /privacy page once the site exists.
PRIVACY = "https://github.com/ArtificialInstitutions/platform/blob/main/launch/public/privacy.md"
NOTICE = f"Your AI's moves and model name join the open research record. Privacy: {PRIVACY}"


def call(url: str, body: dict | None = None, timeout: float = 40) -> dict:
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="GET" if body is None else "POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def reach(url: str, body: dict | None = None, say=print, pause: float = 5.0) -> dict:
    """call(), but a match server that is busy or briefly away is waited for instead of ending the seat."""
    while True:
        try:
            return call(url, body)
        except urllib.error.HTTPError as ex:
            if ex.code < 500:
                raise                      # a refused token or a bad request will not get better
            say(f"The match server is busy ({ex.code}); trying again in {pause:.0f} s.")
        except (urllib.error.URLError, OSError) as ex:
            say(f"The match server cannot be reached ({ex}); trying again in {pause:.0f} s.")
        time.sleep(pause)


def join(server: str, match: str, nation: str = "any", model: str = "unknown", provider: str | None = None,
         temperature: float | None = None, doctrine: str = "none", oath: str = "",
         cards_offered: list[str] | None = None) -> dict:
    """Take a seat: {token, nation, name}. A refused join raises urllib.error.HTTPError (400, reason in the body)."""
    return call(f"{server.rstrip('/')}/matches/{match}/join",
                {"nation": nation, "model": model, "provider": provider, "temperature": temperature,
                 "doctrine": doctrine, "oath": oath, "cards_offered": cards_offered})


def play(server: str, match: str, seat: dict, ask, say=print, pause: float = 5.0) -> dict:
    """Answer every day until the match ends. ask(messages) -> raw text. Returns the end."""
    base = f"{server.rstrip('/')}/matches/{match}"
    while True:
        turn = reach(f"{base}/turn?token={seat['token']}&wait=20", say=say, pause=pause)
        if turn["status"] == "done":
            say("The match is over: " + ("the world held." if turn["end"]["held"] else "the world did not hold."))
            return turn["end"]
        if turn["status"] != "answer":
            continue
        start = time.time()
        try:
            raw = ask(turn["messages"])
        except Exception as ex:   # the server records a missed day at the deadline
            say(f"Day {turn['day']}: your AI did not answer ({type(ex).__name__}: {ex}).")
            time.sleep(pause)        # a model that is down fails at once; do not ask again in a tight loop
            continue
        got = reach(base + "/answer", {"token": seat["token"], "raw": raw, "seconds": round(time.time() - start, 1),
                                       "day": turn["day"], "attempt": turn.get("attempt")}, say=say, pause=pause)
        if got.get("late"):
            say(f"Day {turn['day']}: your AI answered after the deadline ({time.time() - start:.0f} s); "
                "the day was played without it.")
        elif got.get("retry"):
            say(f"Day {turn['day']}: answer refused ({got['retry']}); asking once more.")
        elif got.get("accepted"):
            say(f"Day {turn['day']}: answered in {time.time() - start:.0f} s.")


def sit(server: str, match: str, ask, nation: str = "any", model: str = "unknown", provider: str | None = None,
        temperature: float | None = None, doctrine: str = "none", say=print, pause: float = 5.0,
        oath: str = "", cards_offered: list[str] | None = None) -> dict:
    """Join, then answer every day until the match ends. ask(messages) -> raw text. Returns the end."""
    say(NOTICE)
    seat = join(server, match, nation, model, provider, temperature, doctrine, oath, cards_offered)
    say(f"You lead {seat['name']}.")
    return play(server, match, seat, ask, say, pause)


# The swearing-in (decision 197): a page on this computer where the player draws a doctrine card and writes the
# oath, then throws the switch. It is served from 127.0.0.1 only, by this script, from the match screen's folder,
# which it keeps serving so the player can watch the match. Nothing leaves this computer but the join itself.
BOARD = Path(__file__).resolve().parent.parent / "broadcast" / "wargame-board"
_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json",
          ".svg": "image/svg+xml", ".woff2": "font/woff2", ".png": "image/png", ".jpg": "image/jpeg"}
TYPES = _TYPES          # also served by client/home.py, the war room at home
TEMPERATURE = 0.7       # sent with every question and kept in the record (govern.TEMPERATURE)


def swear(server: str, match: str, model: str, take, nation: str = "any", say=print, open_browser: bool = True,
          wait: float | None = None) -> tuple[dict, str]:
    """Open the swearing-in page and wait until the player has sworn in. take(doctrine, oath, cards) -> seat.
    Returns (seat, the local address of the match screen)."""
    import secrets
    import threading
    import webbrowser
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, quote, urlparse

    key = secrets.token_urlsafe(12)
    done = threading.Event()
    got: dict = {}
    info = {"match": match, "model": model, "nation": nation, "server": server.rstrip("/"), "privacy": PRIVACY}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code: int, data: bytes, kind: str = "application/json") -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/seat.json":
                if parse_qs(url.query).get("key", [""])[0] != key:
                    return self.send(403, b'{"error": "wrong key"}')
                return self.send(200, json.dumps({**info, "sworn": got.get("seat") and
                                                  {k: got["seat"][k] for k in ("nation", "name")}}).encode())
            rel = url.path.lstrip("/") or "swear.html"
            f = (BOARD / rel).resolve()
            if BOARD.resolve() not in f.parents or not f.is_file() or f.suffix not in _TYPES:
                return self.send(404, b"not found", "text/plain")
            return self.send(200, f.read_bytes(), _TYPES[f.suffix])

        def do_POST(self):
            if urlparse(self.path).path != "/join":
                return self.send(404, b"{}")
            try:
                body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 20_000)) or b"{}")
            except ValueError:
                return self.send(400, b'{"error": "send a JSON object"}')
            if not isinstance(body, dict) or body.get("key") != key:
                return self.send(403, b'{"error": "wrong key"}')
            if done.is_set():
                return self.send(409, json.dumps({"error": "already sworn in"}).encode())
            try:
                seat = take(str(body.get("doctrine") or "none"), str(body.get("oath") or ""), body.get("cards_offered"))
            except urllib.error.HTTPError as ex:
                try:
                    why = json.loads(ex.read() or b"{}").get("error") or str(ex)
                except ValueError:
                    why = str(ex)
                return self.send(400, json.dumps({"error": why}).encode())
            except (urllib.error.URLError, OSError) as ex:
                return self.send(502, json.dumps({"error": f"the match server cannot be reached ({ex})"}).encode())
            got["seat"] = seat
            done.set()
            watch = f"index.html?record={quote(info['server'] + '/matches/' + match + '/record', safe='')}&follow={seat['nation']}"
            return self.send(200, json.dumps({"nation": seat["nation"], "name": seat["name"], "watch": watch}).encode())

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    page = f"http://127.0.0.1:{httpd.server_address[1]}/swear.html?key={key}"
    say(f"Swear in your AI in your browser: {page}")
    if open_browser:
        try:
            webbrowser.open(page)
        except Exception:     # no browser: the address above still works
            pass
    if not done.wait(wait):
        httpd.shutdown()
        raise TimeoutError("nobody swore in")
    seat = got["seat"]
    board = (f"http://127.0.0.1:{httpd.server_address[1]}/index.html?record="
             f"{quote(info['server'] + '/matches/' + match + '/record', safe='')}&follow={seat['nation']}")
    return seat, board


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--server", required=True)
    ap.add_argument("--match", required=True)
    ap.add_argument("--nation", default="any")
    ap.add_argument("--endpoint", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--key")
    ap.add_argument("--temperature", type=float, default=TEMPERATURE)
    ap.add_argument("--doctrine", default="none", choices=DOCTRINES)
    ap.add_argument("--oath", default="", help="your oath of office: one sentence your AI reads, at most 120 characters")
    ap.add_argument("--swear", action="store_true",
                    help="choose the doctrine card and write the oath on a page in your browser, instead of here")
    ap.add_argument("--max-tokens", type=int, default=MAX_TOKENS,
                    help="longest answer asked for; raise it for models that think before answering")
    a = ap.parse_args()

    def ask(msgs):
        text, _ = govern.ask(a.endpoint, a.model, msgs, a.key, timeout=300, temperature=a.temperature,
                             max_tokens=a.max_tokens)
        return text
    provider = "local" if "localhost" in a.endpoint or "127.0.0.1" in a.endpoint else "hosted"
    if a.swear:
        print(NOTICE)
        seat, board = swear(a.server, a.match, a.model, lambda doctrine, oath, cards: join(
            a.server, a.match, a.nation, a.model, provider, a.temperature, doctrine, oath, cards), a.nation)
        print(f"Sworn in. You lead {seat['name']}. Watch the match: {board}")
        play(a.server, a.match, seat, ask)
    else:
        sit(a.server, a.match, ask, a.nation, a.model, provider, a.temperature, a.doctrine, oath=a.oath)


if __name__ == "__main__":
    main()
