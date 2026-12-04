#!/usr/bin/env python3
"""The game in your browser, on your own machine.

    python3 client/app.py        opens the page; everything else happens there

On a Mac, double-click Play.command in the repository folder instead. The page lets you take a country, write
your constitution, pick the model that governs, start a game, watch it with the AI's own reasoning, revise the
constitution at the three conventions, and read past matches. Nothing leaves this machine: the page is served
to this machine only, and the world, the model and your texts stay here.
"""
import sys

if sys.version_info < (3, 11):
    sys.exit("This needs Python 3.11 or newer; this is Python %d.%d.\n"
             "On a Mac: install Python from https://www.python.org/downloads/ and start this again."
             % sys.version_info[:2])

import argparse
import json
import secrets
import re
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import play  # noqa: E402  (checks numpy and scipy, and sets the paths)
import screens
import govern  # noqa: E402
from world_engine import briefing, match  # noqa: E402
from world_engine.build import build_engine, build_world  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EMBLEM = ROOT / "design" / "emblem" / "svg"
GUIDE = ROOT / "client" / "constitution-guide.json"     # the questions a player is walked through
PROFILES = ROOT / "client" / "constitution-profiles.json"  # a constitution from a profile of political currents
NONE = ROOT / "client" / "no-constitution.json"         # the one standard text of a match with no constitution
CUT = ROOT / "client" / "constitution-cut.json"         # the rule that cuts a real constitution down
LIBRARY = ROOT / "client" / "constitutions"             # real constitutions, with their source and licence
CONNECT = ROOT / "client" / "connect" / "index.html"   # the connection check: can a browser reach the model directly?
BOARD = ("population_millions", "income_per_person_dollars", "life_expectancy_years", "life_satisfaction_0_to_10",
         "public_debt_percent_of_gdp", "electoral_democracy_0_to_1", "extreme_poverty_percent",
         "share_65_and_over_percent", "co2_tonnes_per_person", "civil_war")
SAFE = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9._-]*$")
MAX_TEXT = 20_000  # characters of a constitution


class Game:
    """Everything the page talks to: the engine, the folder of matches, and the one game that may be running."""

    def __init__(self, folder: Path, constitution: Path):
        self.folder, self.constitution = folder, constitution
        self.engine = self.names = self.board = None
        self.error = ""
        self.lock = threading.Lock()
        self.thread: threading.Thread | None = None
        self.current: Path | None = None
        self.go = threading.Event()
        self.monitor = play.Monitor()
        threading.Thread(target=self._prepare, daemon=True).start()

    def _prepare(self) -> None:
        try:
            engine = build_engine()
            world = build_world(seed=2026, engine=engine, keep_snapshots=False)
            names, st = match.country_names(), world.state
            board = []
            for c in st.countries:
                f = briefing.figures(st, st.index[c])
                board.append({"code": c, "name": names.get(c, c), **{k: f[k] for k in BOARD}})
            self.names, self.board, self.engine = names, sorted(board, key=lambda b: b["name"]), engine
        except Exception as ex:  # shown on the page instead of a page that waits for ever
            self.error = f"{type(ex).__name__}: {ex}"

    # --- what the page reads ---------------------------------------------------------------------------
    def running(self) -> bool:
        return bool(self.thread and self.thread.is_alive())

    def text(self) -> str:
        """The player's own constitution as last used; empty until one is written (decision 145: no starter
        text stands in for it)."""
        return self.constitution.read_text() if self.constitution.exists() else ""

    def matches(self) -> list[dict]:
        out = []
        for d in sorted((p for p in self.folder.glob("*") if (p / "live.json").exists()), reverse=True)[:200]:
            try:
                live = json.loads((d / "live.json").read_text())
            except ValueError:
                continue
            names = live.get("names") or ({live["country"]: live["name"]} if live.get("country") else {})
            seats = live.get("seats") or {}
            res = (live.get("result") or {}).get("seats") or {}
            out.append({"id": d.name, "mode": live.get("mode"), "state": live.get("state"), "seed": live.get("seed"),
                        "countries": list(names.values()),
                        "government": live.get("government") or ", ".join(sorted({s["government"] for s in seats.values()})),
                        "result": {names.get(c, c): {"gain": r["gain"], "outcome": r["outcome"]} for c, r in res.items()}})
        return out

    def state(self) -> dict:
        return {"ready": self.engine is not None, "error": self.error, "countries": self.board or [],
                "servers": govern.find(), "constitution": self.text(), "starter": play.STARTER.read_text(),
                "guide": json.loads(GUIDE.read_text()), "profiles": json.loads(PROFILES.read_text()), "none": json.loads(NONE.read_text()),
                "cut": json.loads(CUT.read_text()), "constitutions": json.loads((LIBRARY / "index.json").read_text()),
                "running": self.running(), "current": self.current.name if self.current else None,
                "temperature": govern.TEMPERATURE, "matches": self.matches()}

    def live(self, which: str | None) -> dict | None:
        folder = self.folder / which if which else self.current
        if folder is None or (which and (not SAFE.match(which) or not folder.is_dir())):
            return None
        file = folder / "live.json"
        return {**json.loads(file.read_text()), "id": folder.name} if file.exists() else None   # id: for its screens

    # --- what the page asks for ------------------------------------------------------------------------
    def start(self, ask: dict) -> dict:
        with self.lock:
            if self.engine is None:
                raise play.Stop("The world is still being built. Try again in a moment.")
            if self.running():
                raise play.Stop("A game is already running.")
            mode = ask.get("mode")
            if mode not in play.MODES:
                raise play.Stop("Choose a game.")
            model, endpoint = str(ask.get("model") or ""), str(ask.get("endpoint") or "")
            if not model or not endpoint:
                raise play.Stop("Choose the model that governs.")
            seats = ask.get("seats") or []
            if mode != "table":
                seats = seats[:1]
            if not seats:
                raise play.Stop("Take a country.")
            codes = [play.find_country(str(s.get("country") or ""), self.names, False) for s in seats]
            if len(set(codes)) != len(codes):
                raise play.Stop("Two seats hold the same country.")
            texts = [str(s.get("constitution") or "").strip()[:MAX_TEXT] for s in seats]
            if not all(texts):
                raise play.Stop("Your constitution is empty. Write it first.")
            out = self.folder / f"{time.strftime('%Y-%m-%d-%H%M%S')}-{mode}-{'-'.join(codes)}"
            out.mkdir(parents=True)
            self.constitution.write_text(texts[0] + "\n")                 # the player's own text, kept for next time
            files = []
            written = []
            for code, text, seat in zip(codes, texts, seats):
                file = out / f"constitution-{code}.txt"
                file.write_text(text + "\n")
                files.append(file)
                # how the text was written: the guide's version and what the player answered to each question
                how = seat.get("guide") if isinstance(seat.get("guide"), dict) else None
                if how and len(json.dumps(how)) <= 60_000:
                    (out / f"constitution-{code}.guide.json").write_text(json.dumps(how, ensure_ascii=False, indent=1))
                    written.append(str(how.get("version") or "guide")[:40])
                else:
                    written.append("free text")
            spec = {"mode": mode, "endpoint": endpoint, "seed": int(ask.get("seed") or 1 + secrets.randbelow(999_999)),   # a new world for each match (decision 173)
                    "every_year": bool(ask.get("every_year")), "wait": bool(ask.get("wait", True)),
                    "repeats": max(1, min(int(ask.get("repeats") or 1), 20)),
                    "plan": [(c, f, str(s.get("model") or model), w) for c, f, s, w in zip(codes, files, seats, written)]}
            self.current = out
            self.go.clear()
            self.monitor.clear()
            play.Live(out, mode, spec["seed"]).write("starting", names={c: self.names[c] for c in codes})
            self.thread = threading.Thread(target=self._run, args=(out, spec), daemon=True)
            self.thread.start()
            return {"id": out.name}

    def carry_on(self, ask: dict) -> dict:
        """At a convention: take the revised constitutions, if any, and let the match go on."""
        if not self.running() or self.current is None:
            raise play.Stop("No game is waiting.")
        for code, text in (ask.get("constitutions") or {}).items():
            file = self.current / f"constitution-{code}.txt"
            if SAFE.match(str(code)) and file.exists() and str(text).strip():
                file.write_text(str(text).strip()[:MAX_TEXT] + "\n")
        self.go.set()
        return {"ok": True}

    def _run(self, out: Path, spec: dict) -> None:
        live = play.Live(out, spec["mode"], spec["seed"])
        names = {c: self.names[c] for c, *_ in spec["plan"]}
        try:
            for m in sorted({m for _, _, m, _ in spec["plan"]}):
                live.write("waking", names=names, model=m)
                play.wake(spec["endpoint"], m, None, 900, govern.CONTEXT, self.engine)
            table = Waiting(live, spec["wait"], self.go, out)
            table.monitor = self.monitor
            seats = [play.Player(c, f, m, spec["endpoint"], None, None, 900, govern.CONTEXT, table)
                     for c, f, m, _ in spec["plan"]]
            for seat, (*_, how) in zip(seats, spec["plan"]):
                seat.declared["constitution_written_with"] = how
            a = argparse.Namespace(seed=spec["seed"], repeats=spec["repeats"], every_year=spec["every_year"],
                                   scripted=False)
            if spec["mode"] == "first":
                play.first(a, seats[0], self.names, live, out, self.engine)
            else:
                play.play(a, spec["mode"], seats, self.names, table, live, out, self.engine)
        except (play.Stop, play.Halt) as stop:
            live.write("stopped", names=names, message=str(stop))
        except Exception as ex:
            live.write("stopped", names=names, message=f"{type(ex).__name__}: {ex}")


class Waiting(play.Table):
    """A table whose conventions wait for the page: the player may revise, then presses the button to go on."""

    def __init__(self, live: play.Live, wait: bool, go: threading.Event, folder: Path):
        super().__init__(live, False)
        self.wait, self.go, self.folder = wait, go, folder

    def convention(self, conv: dict) -> None:
        if conv["number"] <= self.seen:
            return
        self.seen = conv["number"]
        if self.snap:
            texts = {c: (self.folder / f"constitution-{c}.txt").read_text() for c in self.snap["names"]}
            self.live.match({**self.snap, "year": conv["year"], "convention": conv["number"], "asking": None},
                            "convention", waiting=self.wait, texts=texts)
        if self.wait:
            self.go.clear()
            self.go.wait()


def serve(game: Game, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def send(self, body: bytes, kind: str, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def file(self, path: Path, kind: str) -> None:
            """A file of a screen, whole or the part a player of films asks for."""
            size, start, end = path.stat().st_size, 0, None
            asked = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
            if asked and (asked.group(1) or asked.group(2)):
                if asked.group(1):
                    start, end = int(asked.group(1)), int(asked.group(2)) if asked.group(2) else size - 1
                else:
                    start, end = max(0, size - int(asked.group(2))), size - 1
                end = min(end, size - 1)
                if start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    return self.end_headers()
            self.send_response(206 if end is not None else 200)
            last = size - 1 if end is None else end
            self.send_header("Content-Type", kind)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(last - start + 1))
            if end is not None:
                self.send_header("Content-Range", f"bytes {start}-{last}/{size}")
            self.end_headers()
            with path.open("rb") as f:
                f.seek(start)
                try:
                    self.wfile.write(f.read(last - start + 1))
                except (BrokenPipeError, ConnectionResetError):     # the film was closed before its end
                    pass

        def screen(self, path: str) -> None:
            """/screen/<globe|paper>/<match>/<file>: a screen of the design session with this match's own data."""
            parts = path.split("/", 4)
            kind, which, name = (parts[2:] + ["", "", ""])[:3]
            folder = game.folder / which if SAFE.match(which) else None
            if kind not in screens.SCREENS or folder is None or not folder.is_dir():
                return self.send_error(404)
            name = name or "index.html"
            found = screens.data(kind, folder) if name == "data.js" else screens.file(kind, name)
            if found is None:
                return self.send_error(404)
            self.file(found, screens.KINDS[found.suffix])

        def json(self, data, status: int = 200) -> None:
            self.send(json.dumps(data, ensure_ascii=False).encode(), "application/json", status)

        def ours(self) -> bool:
            """Only this page may ask for anything: another website open in the same browser may not."""
            host = self.headers.get("Host", "")
            origin = self.headers.get("Origin")
            return host.split(":")[0] in ("127.0.0.1", "localhost") and (origin is None or origin == f"http://{host}")

        def do_GET(self):
            if not self.ours():
                return self.send_error(403)
            path, _, query = self.path.partition("?")
            which = dict(p.split("=", 1) for p in query.split("&") if "=" in p).get("id")
            if path in ("/", "/index.html"):
                return self.send(play.PAGE.read_bytes(), "text/html")
            if path in ("/connect", "/connect/"):
                return self.send(CONNECT.read_bytes(), "text/html")
            if path in ("/emblem-light.svg", "/emblem-dark.svg"):
                file = EMBLEM / ("head-small-slate.svg" if "light" in path else "head-small-silver.svg")
                return self.send(file.read_bytes(), "image/svg+xml") if file.exists() else self.send_error(404)
            if path.startswith("/screen/"):
                return self.screen(path)
            if path == "/api/state":
                return self.json(game.state())
            if path == "/api/live":
                live = game.live(which)
                return self.json(live) if live is not None else self.send_error(404)
            if path == "/api/monitor":
                at = {k: int(v) for k, v in (p.split("=", 1) for p in query.split("&") if "=" in p) if v.isdigit()}
                return self.json(game.monitor.read(at.get("id", 0), at.get("t", 0), at.get("a", 0)))
            if path == "/api/constitution":      # one real constitution, whole and unchanged
                kind = "own" if "own=1" in query.split("&") else "digests" if "digest=1" in query.split("&") else "texts"
                file = LIBRARY / kind / f"{which}.txt" if which and SAFE.match(which) else None   # the text, the project's translation, or its summary
                return self.send(file.read_bytes(), "text/plain") if file and file.exists() else self.send_error(404)
            if path == "/api/question":
                return self.send(game.monitor.question.encode(), "text/plain")
            if path == "/api/file":
                name = dict(p.split("=", 1) for p in query.split("&") if "=" in p).get("name", "")
                folder = game.folder / which if which and SAFE.match(which) else None
                if folder and name in play.SERVED and (folder / name).exists():
                    return self.send((folder / name).read_bytes(), "application/json" if name.endswith(".json") else "text/plain")
            self.send_error(404)

        def do_POST(self):
            if not self.ours() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                return self.send_error(403)
            try:
                ask = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                if self.path == "/api/start":
                    return self.json(game.start(ask))
                if self.path == "/api/continue":
                    return self.json(game.carry_on(ask))
                if self.path == "/api/constitution":
                    game.constitution.write_text(str(ask.get("text") or "").strip()[:MAX_TEXT] + "\n")
                    return self.json({"ok": True})
            except play.Stop as stop:
                return self.json({"error": str(stop)}, 400)
            except (ValueError, TypeError) as ex:
                return self.json({"error": f"{type(ex).__name__}: {ex}"}, 400)
            self.send_error(404)

        def log_message(self, *args):
            pass

    for p in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
        except OSError:
            continue
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server
    raise SystemExit(f"No free port between {port} and {port + 19}. Try --port with another number.")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="The game in your browser, on your own machine.")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--folder", type=Path, default=Path("matches"), help="where matches are kept")
    p.add_argument("--constitution", type=Path, default=Path("my-constitution.txt"))
    p.add_argument("--no-browser", action="store_true")
    a = p.parse_args(argv)
    a.folder.mkdir(parents=True, exist_ok=True)
    server = serve(Game(a.folder, a.constitution), a.port)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Artificial Institutions is open at {url}\nLeave this window open while you play. Close it to stop.", flush=True)
    if not a.no_browser:
        webbrowser.open(url)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        print("\nClosed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
