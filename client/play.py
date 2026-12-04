#!/usr/bin/env python3
"""Play on your own machine: your AI, your constitution, one command.

    python3 client/play.py          asks what it needs, then plays
    python3 client/play.py first    day one: your AI takes one decision for a country (about a minute)
    python3 client/play.py solo     a match: your AI governs one country, every other country keeps its usual course
    python3 client/play.py table    a match with several governments on this machine:
                                    --seat ITA=italy.txt --seat ESP=spain.txt@another-model

The world, the model and your constitution stay on this machine. A page opens in your browser to watch.
Everything is written to a folder under matches/: the record, the match in words, and what the page shows.
"""
import sys

if sys.version_info < (3, 11):
    sys.exit("This needs Python 3.11 or newer; this is Python %d.%d.\n"
             "On a Mac: install Python from https://www.python.org/downloads/ and run this again with python3."
             % sys.version_info[:2])

import argparse
import importlib.util
import json
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_missing = [m for m in ("numpy", "scipy") if importlib.util.find_spec(m) is None]
if _missing:
    sys.exit(f"The engine needs {' and '.join(_missing)}. Install with:\n    python3 -m pip install numpy scipy")

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine" / "src"), str(ROOT / "engine" / "scripts"), str(ROOT / "client")]
import govern  # noqa: E402
import play_match  # noqa: E402
from world_engine import match, newspaper  # noqa: E402
from world_engine.build import build_engine  # noqa: E402

LIVE = "live-1"  # what the watch page reads; not a research record
STARTER = ROOT / "client" / "starter-constitution.txt"
PAGE = ROOT / "client" / "watch" / "index.html"
SERVED = ("live.json", "match.json", "decision.json", "sheet.md", "paper.md")
ACTS = ("declare_war", "ceasefire", "sanctions", "foreign_aid", "nuclear_strike")
SO_FAR = "match-so-far.json"   # the running match in the record's shape; gone when the record is written
MODES = {"first": "day one: one decision, about a minute",
         "solo": "a match alone: your AI governs one country, the others keep their usual course",
         "table": "a match with several governments on this machine"}


class Stop(Exception):
    """Something the player has to set right before a match can start. The message says what."""


class Halt(BaseException):
    """A match that cannot go on: the model cannot read a briefing on this machine. Not an Exception, so that
    the match does not record it as one missed turn and ask again twelve times."""


# --- what the watch page is shown ---------------------------------------------------------------------------
def _policies(turn: dict | None, blocks: dict) -> list[dict]:
    out = []
    for p in (turn or {}).get("policies") or []:
        if isinstance(p, dict) and isinstance(p.get("block"), str):
            b = blocks.get(p["block"], {})
            said = " ".join(str(p.get("measure") or "").split())[:240]  # the government's own account of it
            out.append({"block": p["block"], "name": b.get("name", p["block"]), "setting": p.get("setting"),
                        "unit": b.get("unit", ""), "target": p.get("target"), **({"measure": said} if said else {})})
    return out


def _rules(turn: dict | None, blocks: dict) -> list[dict] | None:
    """The standing rules a turn sent, in words for the page; None when the turn left the rules as they were."""
    if not isinstance(turn, dict) or "standing_rules" not in turn:
        return None
    out = []
    for r in turn.get("standing_rules") or []:
        if isinstance(r, dict):
            out.append({"when": str(r.get("when", ""))[:80], "is": str(r.get("is", ""))[:8], "value": r.get("value"),
                        "then": _policies({"policies": r.get("then")}, blocks)})
    return out


def _ideas(turn: dict | None) -> list[dict]:
    return [{"text": str(i.get("text", ""))[:400], "category": i.get("category")}
            for i in (turn or {}).get("ideas") or [] if isinstance(i, dict)]


def _answer(a: dict, blocks: dict) -> dict:
    """One answer of a government, cut down to what a person reads."""
    turn, meta = a.get("turn"), a.get("meta") or {}
    statement = (turn or {}).get("statement")
    return {"status": a["status"], "note": a.get("note", ""), "statement": str(statement)[:800] if statement else "",
            "policies": _policies(turn, blocks), "ideas": _ideas(turn), "rules": _rules(turn, blocks), "receipt": a.get("receipt"),
            "messages": [{"to": str(x.get("to", ""))[:80], "text": " ".join(str(x.get("text") or "").split())[:400]}
                         for x in (turn or {}).get("messages") or [] if isinstance(x, dict)],
            "pacts": [{k: str(x.get(k, ""))[:80] for k in ("with", "kind", "do")}
                      for x in (turn or {}).get("pacts") or [] if isinstance(x, dict)],
            "watch": [str(x)[:80] for x in (turn or {}).get("watch") or []] if isinstance((turn or {}).get("watch"), list) else None,
            "reasoning": meta.get("reasoning", ""), "thinking": meta.get("thinking", ""),
            "raw": str(a.get("raw") or "")[:govern.MAX_KEPT * 2],
            "repaired": meta.get("repaired", ""), "attempts": meta.get("attempts"),
            "seconds": meta.get("seconds"), "warning": meta.get("warning", "")}


class Live:
    """Writes the one small file the watch page reads, whole each time."""

    def __init__(self, folder: Path, mode: str, seed: int):
        self.folder, self.head = folder, {"format": LIVE, "mode": mode, "seed": seed}

    def write(self, state: str, **more) -> None:
        tmp = self.folder / "live.json.tmp"
        tmp.write_text(json.dumps({**self.head, "state": state, **more}, ensure_ascii=False))
        os.replace(tmp, self.folder / "live.json")

    def match(self, snap: dict, state: str = "running", result: dict | None = None, files: dict | None = None,
              **more) -> None:
        blocks = snap["blocks"]
        self.write(state, year=snap["year"], done=snap["done"], of=snap["of"], asking=snap["asking"],
                   convention=snap["convention"], rules=snap["rules"], first_year=match.FIRST_YEAR,
                   names=snap["names"], series=snap["series"], standing=snap["standing"],
                   seats={c: {"government": s["government"], "kind": s["declared"].get("kind", "")}
                          for c, s in snap["seats"].items()},
                   turns=[{"year": t["year"], "country": t["country"], "kind": t["kind"], "why": t["why"],
                           **_answer(t, blocks)} for t in snap["turns"]],
                   conventions=snap["conventions"],
                   events=[{"id": e["id"], "year": e["year"], "country": e["country"], "type": e["type"],
                            "kind": e["data"].get("kind"), "line": e["line"],
                            # what a government did to another country, for the films (none for a message: it is words)
                            "act": e["data"].get("block") if e["data"].get("block") in ACTS
                            else "pact" if "pact" in e["data"] else None} for e in snap["events"]
                           if e["type"] != "decision"],
                   atlas=snap.get("atlas"),
                   paper=[{"number": ed["number"], "from": ed["from"], "to": ed["to"], "table": ed["table"],
                           "articles": [{k: a[k] for k in ("section", "headline", "deck", "body", "country", "events") if k in a}
                                        for a in ed["articles"]]} for ed in snap.get("paper") or []],
                   # what other countries did in answer to a government in the match is never cut; the rest is
                   answers=[x for x in snap.get("elsewhere") or [] if x.get("line") and x.get("kind") is None],
                   elsewhere=[x for x in snap.get("elsewhere") or [] if x.get("line") and x.get("kind") is not None][-60:],
                   result=result, files=files, **more)

    def first(self, state: str, country: str, name: str, record: dict | None = None) -> None:
        more = {}
        if record:
            more = {"year": record["year"], "government": record["seat"]["government"],
                    "figures": record["briefing"]["you"]["now"],
                    "answers": [_answer(a, record["blocks"]) for a in record["answers"]]}
        self.write(state, country=country, name=name, **more)


def serve(folder: Path, port: int) -> ThreadingHTTPServer:
    """A page server for this machine only: the watch page and the files of this match."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            name = self.path.split("?")[0].lstrip("/")
            file = PAGE if name in ("", "index.html") else folder / name if name in SERVED else None
            if file is None or not file.exists():
                self.send_error(404)
                return
            body = file.read_bytes()
            kind = {".html": "text/html", ".json": "application/json", ".md": "text/plain"}[file.suffix]
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    for p in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
        except OSError:
            continue
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server
    raise Stop(f"No free port between {port} and {port + 19} for the watch page. Try --port with another number.")


# --- the monitor --------------------------------------------------------------------------------------------
class Monitor:
    """What a model on this machine is writing right now, kept in memory for the page. A view for the player:
    nothing in it reaches the engine, and what is kept of an answer is in the record as before."""

    def __init__(self):
        self.lock, self.id, self.now, self.question = threading.Lock(), 0, None, ""

    def clear(self) -> None:
        with self.lock:
            self.now, self.question = None, ""

    def begin(self, country: str, name: str, model: str, year, msgs: list[dict]) -> None:
        with self.lock:
            self.question = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in msgs)
            self.now = {"country": country, "name": name, "model": model, "year": year, "attempt": 0,
                        "asked_characters": len(self.question), "thinking": "", "answer": "",
                        "since": time.time(), "first": None, "seconds": None, "status": None}

    def feed(self, kind: str, text: str) -> None:
        """The client calls this while the model writes: "start" opens an attempt, then "thinking" and "answer"."""
        with self.lock:
            if self.now is None:
                return
            if kind == "start":
                self.id += 1
                self.now.update(attempt=int(text), thinking="", answer="")
            elif kind in ("thinking", "answer"):
                self.now[kind] += text
                self.now["first"] = self.now["first"] or time.time()

    def end(self, status: str | None) -> None:
        with self.lock:
            if self.now is not None:
                self.now.update(status=status or "stopped", seconds=round(time.time() - self.now["since"], 1))

    def read(self, id: int = 0, thinking: int = 0, answer: int = 0) -> dict:
        """What is new for a page that already holds this much of attempt `id`; everything, if it holds another."""
        with self.lock:
            if self.now is None:
                return {"id": 0}
            n = self.now
            if id != self.id:
                thinking = answer = 0
            return {"id": self.id, **{k: n[k] for k in ("country", "name", "model", "year", "attempt",
                                                         "asked_characters", "status")},
                    "from": [thinking, answer], "thinking": n["thinking"][thinking:], "answer": n["answer"][answer:],
                    "waited": round((n["first"] or time.time()) - n["since"], 1), "writing": n["first"] is not None,
                    "seconds": n["seconds"] if n["seconds"] is not None else round(time.time() - n["since"], 1)}


# --- the seats ----------------------------------------------------------------------------------------------
class Table:
    """What the seats of one machine share: the watch page, and one pause per convention for everyone."""

    monitor: Monitor | None = None

    def __init__(self, live: Live, pause: bool):
        self.live, self.pause, self.snap, self.seen, self.first_turn = live, pause, None, 0, None

    def watch(self, snap: dict) -> None:
        self.snap = snap
        # the match so far in the record's shape, for the globe: written before the page is told, once for each
        # moment the world stands still (a government is asked, or a convention meets)
        if (snap["asking"] or snap["convention"] or snap["done"] % 4 == 0) and snap["done"] != getattr(self, "kept", -1):
            self.kept = snap["done"]
            half = self.live.folder / (SO_FAR + ".tmp")
            half.write_text(json.dumps(snap["so_far"](), ensure_ascii=False, allow_nan=False))
            half.replace(self.live.folder / SO_FAR)
        self.live.match(snap, "convention" if snap["convention"] else "running")

    def convention(self, conv: dict) -> None:
        if conv["number"] <= self.seen:
            return
        self.seen = conv["number"]
        stand = (self.snap or {}).get("standing") or {"world": conv["world"], "seats": {conv["country"]: conv["you"]}}
        names = (self.snap or {}).get("names", {})
        print(f"\nConvention {conv['number']} of {conv['of']}, {conv['year']}. So far, against the usual course:")
        for c, s in stand["seats"].items():
            print(f"  {names.get(c, c):<14} {s['gain']:+.2f} good life-years ({match.WORDS[s['verdict']]})")
        print(f"  {'the world':<14} {stand['world']['gain']:+.2f} ({match.WORDS[stand['world']['verdict']]})", flush=True)
        if self.snap:
            self.live.match({**self.snap, "year": conv["year"], "convention": conv["number"], "asking": None}, "convention")
        if self.pause and sys.stdin.isatty():
            input("A constitution may be revised now: edit its file and save it. Press Enter to go on. ")


class Player(play_match.ModelSeat):
    """A seat whose government is a model on this machine and whose constitution is a file."""

    def __init__(self, country, path, model, endpoint, key, temperature, timeout, context, table: Table):
        super().__init__(country, path, model, endpoint, key, temperature, timeout, False, context)
        self.table = table

    def decide(self, briefing: dict, constitution: str):
        screen, status = self.table.monitor, None
        if screen:
            screen.begin(self.country, briefing["country"]["name"], self.model, briefing["year"],
                         govern.messages(constitution, briefing))
            self.on_text = screen.feed
        try:
            a = super().decide(briefing, constitution)
            status = a.status
        finally:
            if screen:
                screen.end(status)
        if a.meta.get("out_of_memory"):
            raise Halt(f"{a.note}\n\nThe question is about {a.meta.get('prompt_characters', 0) // 4:,} tokens long. "
                       "On a machine with 24 GB a model of 7 to 14 billion parameters leaves room for it; "
                       "in LM Studio also check the context length the model is loaded with.")
        if self.table.first_turn is None and a.meta.get("seconds"):
            self.table.first_turn = a.meta["seconds"]
        return a

    def revise(self, convention: dict):
        self.table.convention(convention)
        return self.path.read_text()


# --- setting up ---------------------------------------------------------------------------------------------
def choose(question: str, options: list[str], default: int = 0) -> int:
    for k, o in enumerate(options, 1):
        print(f"  {k}. {o}")
    while True:
        got = input(f"{question} [{default + 1}] ").strip()
        if not got:
            return default
        if got.isdigit() and 1 <= int(got) <= len(options):
            return int(got) - 1


def find_model(a, ask: bool) -> tuple[str, str]:
    """The model server and the model to use: what was named, or what answers on this machine."""
    key = os.environ.get(a.key_env) if a.key_env else None
    if a.endpoint:
        try:
            found = [{"name": a.endpoint, "endpoint": a.endpoint, "models": govern.models(a.endpoint, key)}]
        except Exception:
            if a.model:
                return a.endpoint, a.model
            raise Stop(f"No model server answers at {a.endpoint}.")
    else:
        found = govern.find()
    if not found:
        raise Stop("No model server answers on this machine.\n"
                   "  Ollama: install it from https://ollama.com, then in a terminal: ollama pull <a model>\n"
                   "  LM Studio: load a model, then start its local server (Developer tab).\n"
                   "Then run this again. For a server elsewhere: --endpoint URL --model NAME.")
    if a.model:
        with_it = next((f for f in found if a.model in f["models"]), found[0])
        return with_it["endpoint"], a.model
    offers = [(f, m) for f in found for m in f["models"]]
    if not offers:
        raise Stop(f"{found[0]['name']} is running but has no model. With Ollama: ollama pull <a model>. "
                   "With LM Studio: download and load one.")
    if len(offers) == 1 or not ask:
        if len(offers) > 1:
            raise Stop("Several models are available; name one with --model:\n  " + "\n  ".join(m for _, m in offers))
        return offers[0][0]["endpoint"], offers[0][1]
    print("\nWhich model governs?")
    f, m = offers[choose("Model", [f"{m}  ({f['name']})" for f, m in offers])]
    return f["endpoint"], m


def find_country(given: str | None, names: dict, ask: bool) -> str:
    by_name = {n.lower(): c for c, n in names.items()}
    while True:
        if not given:
            given = input("\nWhich country? A name or a three-letter code [Italy] ").strip() if ask else "ITA"
            given = given or "ITA"
        code = given.upper() if given.upper() in names else by_name.get(given.lower())
        if code:
            return code
        if not ask:
            raise Stop(f"No country called {given!r}. Use a name as in the list of countries or a code such as ITA.")
        near = [n for n in names.values() if given.lower() in n.lower()][:6]
        print(f"No country called {given!r}." + (f" Did you mean: {', '.join(near)}?" if near else ""))
        given = None


def find_constitution(path: Path, ask: bool) -> Path:
    if not path.exists():
        path.write_text(STARTER.read_text())
        print(f"\nThere was no {path}, so a starter constitution was written there.")
        if ask:
            input("Read it and change it as you like (any text editor), save it, then press Enter to start. ")
    if not path.read_text().strip():
        raise Stop(f"{path} is empty. Write your constitution in it.")
    return path


def wake(endpoint: str, model: str, key, timeout: float, context: int, engine=None) -> None:
    """Wake the model with a question as long as a real briefing, so that a model too large for this machine
    fails here, before a match starts, and not on its first turn."""
    print(f"\nWaking {model} with a question as long as a briefing (a first answer can take a minute) ...", flush=True)
    start = time.time()
    filler = govern.menu_lines((engine or build_engine()).catalogue.briefing())
    question = ("This is a test of length before a game starts. Read the list below, then answer with the single "
                f"word: ready\n\n{filler}\n\n{filler}\n\nAnswer with the single word: ready")
    try:
        text, info = govern.ask(endpoint, model, [{"role": "user", "content": question}],
                                key, min(timeout, 300), govern.TEMPERATURE, context, 2000)
    except govern.ServerError as ex:
        raise Stop(str(ex))
    except Exception as ex:
        raise Stop(f"The model did not answer: {type(ex).__name__}: {ex}")
    print(f"It answers ({time.time() - start:.0f} s" + (f", asked through Ollama with a context of {context} tokens"
                                                        if info.get("interface") == "ollama" else "") + ").", flush=True)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Play on your own machine: your AI, your constitution.")
    p.add_argument("mode", nargs="?", choices=list(MODES), help="; ".join(f"{k}: {v}" for k, v in MODES.items()))
    p.add_argument("--country", help="a name or three-letter code (default: Italy)")
    p.add_argument("--constitution", type=Path, default=Path("my-constitution.txt"), help="a text file (default: my-constitution.txt)")
    p.add_argument("--seat", action="append", default=[], metavar="CODE=FILE[@MODEL]", help="for table: one seat; repeat for more")
    p.add_argument("--scripted", action="store_true", help="for table: scripted governments take the free Mediterranean seats")
    p.add_argument("--model", help="the model's name in your model server")
    p.add_argument("--endpoint", help="the model server (default: Ollama or LM Studio on this machine)")
    p.add_argument("--key-env", help="name of an environment variable holding an API key, for a hosted model")
    p.add_argument("--context", type=int, default=govern.CONTEXT, help="context length asked of Ollama, in tokens")
    p.add_argument("--temperature", type=float, default=None)
    p.add_argument("--timeout", type=float, default=900, help="seconds to wait for one answer")
    p.add_argument("--seed", type=int, default=2026, help="which world: the same number gives the same luck")
    p.add_argument("--repeats", type=int, default=1, help="for first: put the same question this many times")
    p.add_argument("--every-year", action="store_true", help="governments decide every year instead of once a term")
    p.add_argument("--no-pause", action="store_true", help="do not wait at the three conventions")
    p.add_argument("--no-page", action="store_true", help="no watch page")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--out", type=Path, default=None, help="folder to write to (default: a new one under matches/)")
    a = p.parse_args(argv)
    ask = sys.stdin.isatty() and sys.stdout.isatty()
    try:
        return run(a, ask)
    except (Stop, Halt) as stop:
        print(f"\n{stop}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped.")
        return 130


def run(a, ask: bool) -> int:
    mode = a.mode or ("table" if a.seat else None)
    if mode is None:
        mode = list(MODES)[choose("What do you want to play?", list(MODES.values()))] if ask else "solo"
    names = match.country_names()
    key = os.environ.get(a.key_env) if a.key_env else None
    endpoint, model = find_model(a, ask)

    plan: list[tuple[str, Path, str]] = []  # country, constitution file, model
    if mode == "table":
        if not a.seat:
            raise Stop("A table needs seats: --seat ITA=italy.txt --seat ESP=spain.txt")
        for s in a.seat:
            code, _, rest = s.partition("=")
            file, _, other = rest.partition("@")
            if not file:
                raise Stop(f"Write a seat as CODE=FILE or CODE=FILE@MODEL, not {s!r}.")
            if not Path(file).exists():
                raise Stop(f"There is no file {file}.")
            plan.append((find_country(code, names, False), Path(file), other or model))
        if len({c for c, *_ in plan}) != len(plan):
            raise Stop("Two seats hold the same country.")
    else:
        country = find_country(a.country, names, ask and not a.country)
        plan.append((country, find_constitution(a.constitution, ask), model))

    engine = build_engine()
    for m in sorted({m for *_, m in plan}):
        wake(endpoint, m, key, a.timeout, a.context, engine)

    out = a.out or Path("matches") / f"{time.strftime('%Y-%m-%d-%H%M%S')}-{mode}-{'-'.join(c for c, *_ in plan)}"
    out.mkdir(parents=True, exist_ok=True)
    live = Live(out, mode, a.seed)
    live.write("starting", names={c: names[c] for c, *_ in plan})
    server = None
    if not a.no_page:
        server = serve(out, a.port)
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f"\nWatch it here: {url}", flush=True)
        if ask:
            webbrowser.open(url)

    table = Table(live, not a.no_pause)
    seats = [Player(c, f, m, endpoint, key, a.temperature, a.timeout, a.context, table) for c, f, m in plan]
    code = first(a, seats[0], names, live, out, engine) if mode == "first" else \
        play(a, mode, seats, names, table, live, out, engine)

    if server and ask:
        try:
            input("\nThe page stays open while this runs. Press Enter to close it. ")
        except EOFError:
            pass
    return code


def first(a, seat: Player, names: dict, live: Live, out: Path, engine) -> int:
    c = seat.country
    print(f"\nDay one. {names[c]}, {match.FIRST_YEAR}: {seat.model} reads its first briefing and decides once"
          + (f", {a.repeats} times over" if a.repeats > 1 else "") + ".", flush=True)
    live.first("asking", c, names[c])
    record = match.one_decision(seat, a.seed, engine, a.repeats)
    (out / "decision.json").write_text(json.dumps(record, ensure_ascii=False, allow_nan=False))
    live.first("finished", c, names[c], record)
    for k, ans in enumerate(record["answers"], 1):
        shown = _answer(ans, record["blocks"])
        print(f"\nAnswer {k}: {ans['status']}" + (f" ({ans['note']})" if ans["note"] else "")
              + (f", {shown['seconds']:.0f} s" if shown["seconds"] else ""))
        for pol in shown["policies"]:
            print(f"  {pol['name']}: {pol['setting']} {pol['unit']}" + (f" ({pol['target']})" if pol["target"] else ""))
        for idea in shown["ideas"]:
            print(f"  new idea: {idea['text']}")
        if shown["statement"]:
            print(f'  "{shown["statement"]}"')
        for r in (shown["receipt"] or {}).get("refused", []):
            print(f"  sent back: {r}")
    print(f"\nWrote {out / 'decision.json'}.")
    return 0 if any(x["status"] == "sent" for x in record["answers"]) else 1


def play(a, mode: str, seats: list, names: dict, table: Table, live: Live, out: Path, engine) -> int:
    every = list(seats)
    if mode == "table" and a.scripted:
        taken = {s.country for s in seats}
        every += [match.Scripted(c, *v) for c, v in play_match.SCRIPTED.items() if c not in taken]
    rules = match.Rules(turn_years=1 if a.every_year else 4)
    turns = rules.years // rules.turn_years
    print(f"\nThe match: {rules.years} years of government from {match.FIRST_YEAR}, {turns} turns each, three "
          f"conventions, then {rules.after} years that still count. Governments: "
          + ", ".join(f"{names[s.country]} ({s.government})" for s in every) + ".\n", flush=True)

    told = []

    def say(line: str) -> None:
        print(line, flush=True)
        if table.first_turn and not told:
            told.append(1)
            left = table.first_turn * (turns * len(seats) - 1)
            print(f"      that answer took {table.first_turn:.0f} s; at this pace the match needs about "
                  f"{max(1, round(left / 60))} more minutes of thinking", flush=True)

    record = match.play(every, seed=a.seed, rules=rules, engine=engine, say=say, watch=table.watch)
    (out / "match.json").write_text(json.dumps(record, ensure_ascii=False, allow_nan=False))
    (out / SO_FAR).unlink(missing_ok=True)
    (out / "sheet.md").write_text(match.sheet(record))
    (out / "paper.md").write_text(newspaper.markdown(record["paper"]))   # Acta Diurna, every edition, to read or print
    same = match.replay(record, engine) == record["checksum"]
    res = record["result"]
    live.match(table.snap, "finished", result=res, files={"replays": same, "folder": str(out)})

    print(f"\nThe world ended {match.WORDS[res['world']['verdict']]} its usual course ({res['world']['gain']:+.2f}).")
    for c, r in sorted(res["seats"].items(), key=lambda cr: -cr[1]["gain"]):
        print(f"  {record['names'][c]:<14} {r['score']:6.2f} good life-years, {r['usual']:6.2f} on its usual course, "
              f"{r['gain']:+.2f}  {r['outcome']}")
    by = {}
    for t in record["turns"]:
        if t["country"] in {s.country for s in seats}:
            by[t["status"]] = by.get(t["status"], 0) + 1
    print("Turns of the models: " + ", ".join(f"{n} {k}" for k, n in sorted(by.items())) + ".")
    print(f"The record replays exactly: {'yes' if same else 'NO'}.\nWrote {out / 'match.json'} and {out / 'sheet.md'}.")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
