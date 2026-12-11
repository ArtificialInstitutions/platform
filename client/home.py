"""Play the escalation wargame at home, on this computer only.

    python3 client/home.py                  # or double-click "Play at home.command" on a Mac

Two ways to play alone (decision 2026-12-11-play-at-home), both chosen on a page that opens in your browser:

- Versus: your AI leads one nation against seven house AIs (the game's own simple leaders). You swear it in first.
- Solo: your AI leads all eight nations, as the project's own test matches do.

Everything runs here: a match server, the house AIs, the seats of your AI and the match screen. Your AI is asked
through its own server on this computer (LM Studio or Ollama); nothing is sent anywhere else. Each match is written
to my-matches/ as a full record (wargame-record/7, venue "home"), which replays exactly.

Needs Python 3.9 or newer and numpy (the match's dice). "Play at home.command" finds or installs both.
"""
from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
import types
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "client"))
if "world_engine" not in sys.modules:
    # The wargame needs only world_engine.rng and world_engine.wargame. The package's own __init__ loads the whole
    # 48-year world (and scipy), which a player at home does not need: register the package without running it.
    _pkg = types.ModuleType("world_engine")
    _pkg.__path__ = [str(ROOT / "engine" / "src" / "world_engine")]
    sys.modules["world_engine"] = _pkg

import govern  # noqa: E402
import wargame_seat  # noqa: E402
from world_engine.wargame import data as D  # noqa: E402
from world_engine.wargame.server import serve  # noqa: E402

BOARD = wargame_seat.BOARD
DEADLINE = 600.0     # at home nobody waits for anyone else: a slow model on a small Mac should never lose a day
MODES = ("versus", "solo")
SCENARIOS = ("invasion", "neutral", "cyberattack")
# Context asked of LM Studio when it loads the model for us: one seat is about 3,000 to 5,000 tokens a question;
# eight seats on one model need a slot each (decision 194's test match: 8 slots, 32k, median 72 s an answer).
CONTEXT = {"versus": 16384, "solo": 32768}
SLOTS = {"versus": 1, "solo": 8}
MINE = "my-matches"


def lms() -> str | None:
    """LM Studio's command line, where it is installed (it is not on the PATH until the player adds it)."""
    found = shutil.which("lms")
    if found:
        return found
    home = Path.home() / ".lmstudio" / "bin" / "lms"
    return str(home) if home.is_file() else None


def run(cmd: list[str], timeout: float = 300) -> tuple[bool, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode == 0, (p.stdout + p.stderr).strip()[-400:]
    except (OSError, subprocess.SubprocessError) as ex:
        return False, str(ex)


def lmstudio_model(endpoint: str, model: str) -> dict:
    """What LM Studio says of a model: {state: loaded|not-loaded, loaded_context_length?}; {} if it does not say."""
    base = endpoint.rstrip("/").removesuffix("/v1")
    try:
        with urllib.request.urlopen(f"{base}/api/v0/models/{quote(model, safe='')}", timeout=3) as r:
            said = json.loads(r.read())
        return said if isinstance(said, dict) and "error" not in said else {}
    except (urllib.error.URLError, OSError, ValueError):
        return {}


def prepare(endpoint: str, model: str, mode: str, say=print) -> str:
    """Make sure LM Studio has the model loaded with room for the seats. Returns a note for the page ("" if fine).
    Ollama sets the context for each question itself (govern.ask), so it needs nothing here."""
    if govern.is_ollama(endpoint):
        return ""
    info = lmstudio_model(endpoint, model)
    if not info:
        return ""                          # not LM Studio, or an older one: ask it as it is
    need = CONTEXT[mode]
    have = info.get("loaded_context_length") or 0
    if info.get("state") == "loaded" and have >= need:
        return ""
    cli = lms()
    if not cli:
        if info.get("state") == "loaded":
            return (f"Your model is loaded with room for {have} tokens; {need} works better. In LM Studio, load it "
                    f"again with a context length of {need}.")
        return ""                          # LM Studio loads it when first asked, with its own settings
    if info.get("state") == "loaded":
        say(f"Loading {model} again with room for {need} tokens...")
        run([cli, "unload", model], 60)
    else:
        say(f"Loading {model} in LM Studio...")
    ok, out = run([cli, "load", model, "--parallel", str(SLOTS[mode]), "-c", str(need), "-y"])
    if not ok:                             # an LM Studio without --parallel
        ok, out = run([cli, "load", model, "-c", str(need), "-y"])
    if not ok:
        say(f"LM Studio could not load {model}: {out}")
        return f"LM Studio could not load the model ({out[-160:]}). Load it in LM Studio yourself and try again."
    return ""


class Home:
    """The match server, the seats of the player's AI and the page that starts it all, on 127.0.0.1 only."""

    def __init__(self, records: Path, port: int = 0, say=print):
        self.records, self.say = records, say
        self.records.mkdir(parents=True, exist_ok=True)
        self.matches = serve("127.0.0.1", 0, records, DEADLINE, venue="home")
        threading.Thread(target=self.matches.serve_forever, daemon=True).start()
        self.server = f"http://127.0.0.1:{self.matches.server_address[1]}"
        self.key = secrets.token_urlsafe(12)
        self.lock = threading.Lock()
        self.game: dict | None = None      # the match being set up or played
        self.log: list[str] = []
        self.page = ThreadingHTTPServer(("127.0.0.1", port), self.handler())
        threading.Thread(target=self.page.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.page.server_address[1]}/play.html?key={self.key}"

    # what the page shows
    def note(self, line: str, page: bool = True) -> None:
        self.say(line)
        if not page:
            return
        with self.lock:
            self.log = [*self.log[-30:], time.strftime("%H:%M ") + line]

    def status(self) -> dict:
        found = govern.find()
        game = None
        if self.game:
            live = self.matches.lobby.matches.get(self.game["match"])
            game = {**{k: v for k, v in self.game.items() if k not in ("seats",)},
                    "status": live.status if live else "gone", "day": live.match.day if live else 0}
        return {"servers": found, "lms": bool(lms()), "game": game, "log": self.log[-12:],
                "past": self.past(), "folder": str(self.records), "deadline": DEADLINE}

    def past(self) -> list[dict]:
        out = []
        for f in sorted(self.records.glob("m-*.json"), key=lambda p: p.stat().st_mtime, reverse=True)[:12]:
            try:
                rec = json.loads(f.read_text())
            except (OSError, ValueError):
                continue
            end = rec.get("end") or {}
            mine = sorted({str(s.get("model")) for s in rec.get("seats", {}).values() if not s.get("house")})
            out.append({"match": f.stem, "mode": rec.get("mode"), "scenario": rec.get("scenario"),
                        "outcome": end.get("outcome"), "held": end.get("held"), "days": len(rec.get("rounds", [])),
                        "models": mine, "when": time.strftime("%d %b %H:%M", time.localtime(f.stat().st_mtime)),
                        "watch": "index.html?record=" + quote(f"records/{f.name}", safe="")})
        return out

    def watch(self, follow: str | None) -> str:
        rec = quote(f"{self.server}/matches/{self.game['match']}/record", safe="")
        return f"index.html?record={rec}" + (f"&follow={follow}" if follow else "")

    # starting a match
    def begin(self, body: dict) -> dict:
        mode, scenario = body.get("mode"), body.get("scenario") or "invasion"
        endpoint, model = str(body.get("endpoint") or ""), str(body.get("model") or "")
        if mode not in MODES or scenario not in SCENARIOS:
            raise ValueError("choose a table and a crisis")
        if not endpoint.startswith(("http://127.0.0.1", "http://localhost")) or not model:
            raise ValueError("choose your AI first")
        with self.lock:
            if self.game:
                live = self.matches.lobby.matches.get(self.game["match"])
                if live and live.status != "done":
                    raise ValueError("a match is already being played; wait for its end, or close the Terminal "
                                     "window to stop it")
            self.game = {"mode": mode, "scenario": scenario, "endpoint": endpoint, "model": model, "match": None,
                         "sworn": None, "watch": None, "note": ""}
        self.game["note"] = prepare(endpoint, model, mode, self.note)
        made = wargame_seat.call(self.server + "/matches", {"scenario": scenario, "mode": mode})
        self.game["match"] = made["match"]
        self.note(f"Match {made['match']}: {'your AI against the house' if mode == 'versus' else 'your AI in all eight seats'}"
                  f", {scenario}, {model}.")
        if mode == "versus":
            return {"next": f"swear.html?key={self.key}", "note": self.game["note"]}
        for i, n in enumerate(D.IDS):       # solo: the same model in every seat, no doctrine and no oath (the control)
            seat = wargame_seat.join(self.server, made["match"], n, model, "local", wargame_seat.TEMPERATURE)
            self.seat(seat, announce=i == 0)
        wargame_seat.call(f"{self.server}/matches/{made['match']}/start", {})
        self.game["watch"] = self.watch(None)
        self.note("All eight seats taken; day 1 begins.")
        return {"next": self.game["watch"], "note": self.game["note"]}

    def join(self, body: dict) -> dict:
        """The swearing-in page's join (versus): the player's AI takes a seat, then the house fills the rest."""
        if not self.game or self.game["mode"] != "versus" or self.game["sworn"]:
            raise PermissionError("already sworn in" if self.game and self.game["sworn"] else "no match is waiting")
        g = self.game
        seat = wargame_seat.join(self.server, g["match"], "any", g["model"], "local", wargame_seat.TEMPERATURE,
                                 str(body.get("doctrine") or "none"), str(body.get("oath") or ""),
                                 body.get("cards_offered"))
        g["sworn"] = {"nation": seat["nation"], "name": seat["name"]}
        self.seat(seat)
        wargame_seat.call(f"{self.server}/matches/{g['match']}/start", {})
        g["watch"] = self.watch(seat["nation"])
        self.note(f"Sworn in: your AI leads {seat['name']}. Seven house AIs lead the others.")
        return {"nation": seat["nation"], "name": seat["name"], "watch": g["watch"]}

    def seat(self, seat: dict, announce: bool = True) -> None:
        g = self.game
        name = seat["name"]

        def ask(msgs):
            text, _ = govern.ask(g["endpoint"], g["model"], msgs, None, timeout=DEADLINE,
                                 temperature=wargame_seat.TEMPERATURE, max_tokens=wargame_seat.MAX_TOKENS)
            return text

        def told(line: str) -> None:       # in solo, eight seats each saying "answered" would bury the page
            quiet = g["mode"] == "solo" and ("answered in" in line or "match is over" in line)
            self.note(f"{name}: {line}", page=not quiet)

        def go():
            end = wargame_seat.play(self.server, g["match"], seat, ask, say=told)
            if announce:
                self.note(f"Match over: {end.get('outcome')}. Record: {self.records / (g['match'] + '.json')}")
        threading.Thread(target=go, daemon=True).start()

    # the page
    def handler(self):
        home = self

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

            def answer(self, code: int, body: dict) -> None:
                self.send(code, json.dumps(body, ensure_ascii=False).encode())

            def keyed(self, got: str | None) -> bool:
                return bool(got) and secrets.compare_digest(str(got), home.key)

            def do_GET(self):
                url = urlparse(self.path)
                q = {k: v[0] for k, v in parse_qs(url.query).items()}
                if url.path in ("/home.json", "/seat.json"):
                    if not self.keyed(q.get("key")):
                        return self.answer(403, {"error": "wrong key"})
                    if url.path == "/home.json":
                        return self.answer(200, home.status())
                    g = home.game or {}
                    return self.answer(200, {"match": g.get("match"), "model": g.get("model"), "nation": "any",
                                             "server": home.server, "privacy": wargame_seat.PRIVACY, "venue": "home",
                                             "sworn": g.get("sworn")})
                if url.path.startswith("/records/"):          # a finished match, to watch again
                    f = (home.records / url.path[len("/records/"):]).resolve()
                    if f.parent != home.records.resolve() or not f.is_file() or f.suffix != ".json":
                        return self.send(404, b"not found", "text/plain")
                    return self.send(200, f.read_bytes())
                if url.path == "/":
                    self.send_response(302)
                    self.send_header("Location", f"/play.html?key={home.key}")
                    self.end_headers()
                    return
                f = (BOARD / url.path.lstrip("/")).resolve()
                if BOARD.resolve() not in f.parents or not f.is_file() or f.suffix not in wargame_seat.TYPES:
                    return self.send(404, b"not found", "text/plain")
                return self.send(200, f.read_bytes(), wargame_seat.TYPES[f.suffix])

            def do_POST(self):
                path = urlparse(self.path).path
                try:
                    body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 20_000)) or b"{}")
                except ValueError:
                    return self.answer(400, {"error": "send a JSON object"})
                if not isinstance(body, dict) or not self.keyed(body.get("key")):
                    return self.answer(403, {"error": "wrong key"})
                try:
                    if path == "/begin":
                        return self.answer(200, home.begin(body))
                    if path == "/join":
                        return self.answer(200, home.join(body))
                    if path == "/look":                       # "Look again": start LM Studio's server if we can
                        cli = lms()
                        if cli and not govern.find():
                            run([cli, "server", "start"], 60)
                        return self.answer(200, home.status())
                    return self.answer(404, {"error": "not found"})
                except urllib.error.HTTPError as ex:
                    try:
                        why = json.loads(ex.read() or b"{}").get("error") or str(ex)
                    except ValueError:
                        why = str(ex)
                    return self.answer(400, {"error": why})
                except (ValueError, PermissionError) as ex:
                    return self.answer(409 if isinstance(ex, PermissionError) else 400, {"error": str(ex)})
                except (urllib.error.URLError, OSError) as ex:
                    return self.answer(502, {"error": f"the match server cannot be reached ({ex})"})
        return H


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", default=str(ROOT / MINE), help="where match records are written")
    ap.add_argument("--port", type=int, default=8770, help="the page's port on 127.0.0.1 (another is used if taken)")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()

    cli = lms()
    if cli and not govern.find():
        print("Starting LM Studio's server...")
        run([cli, "server", "start"], 60)
    try:
        home = Home(Path(a.records), a.port)
    except OSError:
        home = Home(Path(a.records), 0)
    print(wargame_seat.NOTICE.replace("join the open research record", "are written into a match record on this "
                                      "computer"))
    print(f"\nThe war room at home is open: {home.url}\nKeep this window open while you play. "
          "Close it (or press Ctrl-C) to stop.\n")
    if not a.no_browser:
        try:
            webbrowser.open(home.url)
        except Exception:      # no browser: the address above still works
            pass
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        print("\nStopped. Your records are in", a.records)
        os._exit(0)


if __name__ == "__main__":
    main()
