"""The match server: a lobby of matches with 8 seats, a deadline every day, and the record for spectators.

Standard library only. Players never send a key or a model here: their own connector (client/wargame_seat.py)
fetches each briefing, asks their AI on their own computer, and posts the raw answer back. The server keeps no
names, emails or addresses; a seat is a random player code.

    GET  /matches                       open and running matches
    POST /matches                       {seed?, scenario?, names?, deadline?, mode?} -> {match}
                                        mode: multiplayer (default), versus (one seat; seven house AIs),
                                        solo (one player's AI in all eight seats), classic
    POST /matches/<id>/join             {nation? ("any"), model, provider?, temperature?, doctrine?, oath?,
                                         cards_offered? (the 3 doctrine ids dealt)} -> {token, nation, name}
    POST /matches/<id>/start            empty seats go to house AIs and day 1 begins
    GET  /matches/<id>/turn?token=..    {status: waiting|answer|done, day, attempt, seconds_left, messages}
    POST /matches/<id>/answer           {token, raw, seconds?} -> {accepted, retry?}
    GET  /matches/<id>/record?since=N   the record so far; rounds after day N only (spectators, the board)
"""
from __future__ import annotations

import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import data as D
from .house import caretaker, house
from .match import LIMITS, RETRY, VENUES, Match, ask_seat

DEADLINE = 120.0         # seconds a day at the start. The first real match (Gemma 4 12B, two seats on one Mac)
#                          took 55 to 75 s a day, so 60 s would have missed days.
MAX_DEADLINE = 300.0     # the deadline grows with the slowest seat, never past this
STRETCH = 1.5            # next day's deadline: 1.5 x the slowest answer today, if that is longer
TAKEOVER = 3             # missed days in a row before the caretaker takes the seat (house.caretaker)


class Live:
    """One match on the server, with the state of every seat's current day."""

    def __init__(self, mid: str, seed: int, mode: str, scenario: str, names: str, deadline: float, out: Path | None,
                 venue: str = "server"):
        self.id, self.base, self.out = mid, float(deadline), out
        self.deadline = self.base                    # today's deadline; adapts to the slowest seat
        self.match = Match(seed, mode, scenario, names, venue=venue)
        self.lock = threading.Condition()
        self.tokens: dict[str, str] = {}             # token -> nation
        self.status = "lobby"
        self.turn: dict[str, dict] = {}              # nation -> {messages, attempt, done, since}
        self.missed: dict[str, int] = {n: 0 for n in D.IDS}
        self.thread: threading.Thread | None = None

    # lobby
    def join(self, body: dict) -> dict:
        with self.lock:
            if self.status != "lobby":
                raise ValueError("this match has started")
            free = [n for n in D.IDS if self.match.seats[n]["house"] and n not in self.tokens.values()]
            want = body.get("nation") or "any"
            nation = self.match.nation(want) if want != "any" else (free[0] if free else None)
            if nation not in free:
                raise ValueError("that seat is taken" if nation else "no free seat")
            if self.match.mode == "versus" and self.tokens:
                raise ValueError("this match is one AI against the house: its one seat is taken")
            doctrine = body.get("doctrine") or "none"
            if doctrine not in D.DOCTRINES:
                raise ValueError(f"doctrine must be one of {', '.join(D.DOCTRINES)}")
            oath, why = D.clean_oath(body.get("oath"))
            if why:
                raise ValueError(why)
            if self.match.mode == "classic":
                oath = ""
            cards = body.get("cards_offered")
            if cards is not None:
                if (not isinstance(cards, list) or len(cards) != 3 or len(set(cards)) != 3
                        or any(c not in D.DOCTRINES for c in cards) or doctrine not in cards):
                    raise ValueError("cards_offered must be the 3 different doctrine ids dealt, the kept one among them")
            token = secrets.token_urlsafe(16)
            self.tokens[token] = nation
            self.match.seats[nation].update(
                player="p-" + secrets.token_hex(4), model=str(body.get("model") or "unknown")[:120],
                provider=str(body.get("provider") or "")[:120] or None, temperature=body.get("temperature"),
                house=False, doctrine=doctrine, oath=oath, cards_offered=cards)
            return {"token": token, "nation": nation, "name": self.match.names[nation]}

    def start(self) -> None:
        with self.lock:
            if self.status != "lobby":
                return
            # the mode in the record must be true of the table: solo is one player's AI in all eight seats
            if self.match.mode == "solo" and len(self.tokens) < len(D.IDS):
                raise ValueError(f"a solo match needs the AI in all eight seats ({len(self.tokens)} taken)")
            for n in D.IDS:
                if self.match.seats[n]["house"]:
                    self.match.seats[n]["model"] = "house-1"
            self.status = "running"
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    # the days
    def run(self) -> None:
        m = self.match
        while not m.done():
            with self.lock:
                m.open_day()
                start = time.time()
                self.turn = {}
                for n in D.IDS:
                    if m.seats[n]["house"]:                  # an empty seat from the start: the house AI
                        ask_seat(m, n, house(m.seed, n, m.seats[n]["doctrine"]))
                    elif m.seats[n].get("house_from_day"):    # a player's AI that dropped out: the caretaker
                        ask_seat(m, n, caretaker(n))
                    else:
                        self.turn[n] = {"messages": m.messages_for(n, m.briefings[n]), "attempt": 1,
                                        "done": False, "since": start}
                self.lock.notify_all()
                while not all(t["done"] for t in self.turn.values()):
                    left = self.deadline - (time.time() - start)
                    if left <= 0:
                        break
                    self.lock.wait(timeout=left)
                took = [t["took"] for t in self.turn.values() if t.get("took")]
                for n, t in self.turn.items():
                    if not t["done"]:
                        if m.pending.get(n, {}).get("status") != "retry":
                            m.answer(n, None, t["attempt"])
                        t["done"] = True
                    if m.pending.get(n, {}).get("status") == "missed":
                        self.missed[n] += 1
                        if self.missed[n] >= TAKEOVER and not m.seats[n].get("house_from_day"):
                            # record /5: the seat stays a player's seat (house: false) with the day the
                            # caretaker took over; each day says who played it (rounds[].seats[].by)
                            m.seats[n]["house_from_day"] = m.day + 1
                    else:
                        self.missed[n] = 0
                m.close_day()
                # a slow local model should not lose days: tomorrow waits 1.5 times today's slowest answer
                self.deadline = max(self.base, min(max(MAX_DEADLINE, self.base), STRETCH * max(took or [0])))
                self.save()
                self.lock.notify_all()
        with self.lock:
            self.status = "done"
            self.save()
            self.lock.notify_all()

    def save(self) -> None:
        if self.out:
            self.out.mkdir(parents=True, exist_ok=True)
            # written beside it, then swapped in: a reader (the home page, a test) never sees a half-written record
            f = self.out / f"{self.id}.json"
            part = f.with_suffix(".json.part")
            part.write_text(json.dumps(self.match.record, ensure_ascii=False))
            part.replace(f)

    # a seat
    def seat_turn(self, token: str, wait: float = 0) -> dict:
        with self.lock:
            n = self.tokens.get(token)
            if not n:
                raise PermissionError("unknown token")
            end = time.time() + wait
            while True:
                t = self.turn.get(n)
                if self.status == "done":
                    return {"status": "done", "end": self.match.record["end"]}
                if t and not t["done"] and self.status == "running":
                    return {"status": "answer", "day": self.match.day, "attempt": t["attempt"],
                            "seconds_left": round(max(0.0, self.deadline - (time.time() - t["since"])), 1),
                            "messages": t["messages"], "nation": n, "name": self.match.names[n]}
                if time.time() >= end:
                    return {"status": "waiting", "day": self.match.day}
                self.lock.wait(timeout=end - time.time())

    def seat_answer(self, token: str, raw, seconds=None, day=None, attempt=None) -> dict:
        with self.lock:
            n = self.tokens.get(token)
            if not n:
                raise PermissionError("unknown token")
            t = self.turn.get(n)
            if not t or t["done"]:
                return {"accepted": False, "late": True}
            # An answer to an earlier day (or an earlier attempt) that arrives after its deadline must not be
            # taken as today's: a slow local model would otherwise play every day with yesterday's briefing.
            if (day is not None and day != self.match.day) or (attempt is not None and attempt != t["attempt"]):
                return {"accepted": False, "late": True}
            why = self.match.answer(n, None if raw is None else str(raw), t["attempt"],
                                    seconds=seconds if isinstance(seconds, (int, float)) else None)
            if why:
                t["messages"] = [*t["messages"], {"role": "assistant", "content": str(raw)},
                                 {"role": "user", "content": RETRY.format(why=why)}]
                t["attempt"] += 1
                return {"accepted": False, "retry": why}
            t["done"] = True
            t["took"] = time.time() - t["since"]
            self.lock.notify_all()
            return {"accepted": True}

    def view(self, since: int = 0) -> dict:
        with self.lock:
            rec = self.match.record
            return {**{k: v for k, v in rec.items() if k != "rounds"},
                    "seats": {n: {k: v for k, v in s.items()} for n, s in rec["seats"].items()},
                    "status": self.status, "day": self.match.day,
                    "rounds": [r for r in rec["rounds"] if r["day"] > since]}

    def summary(self) -> dict:
        free = [n for n in D.IDS if self.match.seats[n]["house"] and n not in self.tokens.values()]
        return {"match": self.id, "status": self.status, "day": self.match.day, "mode": self.match.mode,
                "scenario": self.match.scenario,
                "deadline_seconds": round(self.deadline, 1),
                "free_seats": free if self.status == "lobby" else []}


class Lobby:
    def __init__(self, out: Path | None = None, deadline: float = DEADLINE, venue: str = "server"):
        assert venue in VENUES
        self.matches: dict[str, Live] = {}
        self.out, self.deadline, self.venue = out, deadline, venue
        self.lock = threading.Lock()

    def create(self, body: dict) -> Live:
        mid = "m-" + secrets.token_hex(4)
        seed = int(body.get("seed") if body.get("seed") is not None else secrets.randbelow(2 ** 31))
        mode, scenario = body.get("mode") or "multiplayer", body.get("scenario") or "neutral"
        names = body.get("names") or "hint"
        if mode not in LIMITS:
            raise ValueError(f"mode must be one of {', '.join(LIMITS)}")
        if scenario not in ("neutral", "invasion", "cyberattack") or names not in ("hint", "real", "neutral"):
            raise ValueError("scenario must be neutral, invasion or cyberattack; names hint, real or neutral")
        live = Live(mid, seed, mode, scenario, names, float(body.get("deadline") or self.deadline), self.out,
                    self.venue)
        with self.lock:
            self.matches[mid] = live
        return live


def handler(lobby: Lobby):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):         # no addresses in logs
            pass

        def reply(self, code: int, body: dict) -> None:
            data = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 200_000:
                raise ValueError("too large")
            got = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(got, dict):
                raise ValueError("send a JSON object")
            return got

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def route(self, method: str) -> None:
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            parts = [p for p in url.path.split("/") if p]
            try:
                if parts == ["matches"]:
                    if method == "GET":
                        return self.reply(200, {"matches": [m.summary() for m in lobby.matches.values()]})
                    live = lobby.create(self.body())
                    return self.reply(201, live.summary())
                if len(parts) == 3 and parts[0] == "matches" and parts[1] in lobby.matches:
                    live, what = lobby.matches[parts[1]], parts[2]
                    if method == "POST" and what == "join":
                        return self.reply(200, live.join(self.body()))
                    if method == "POST" and what == "start":
                        live.start()
                        return self.reply(200, live.summary())
                    if method == "GET" and what == "turn":
                        return self.reply(200, live.seat_turn(q.get("token", ""), min(float(q.get("wait", 0)), 25)))
                    if method == "POST" and what == "answer":
                        b = self.body()
                        return self.reply(200, live.seat_answer(str(b.get("token", "")), b.get("raw"), b.get("seconds"),
                                                                b.get("day"), b.get("attempt")))
                    if method == "GET" and what == "record":
                        return self.reply(200, live.view(int(q.get("since", 0))))
                return self.reply(404, {"error": "not found"})
            except PermissionError as ex:
                return self.reply(403, {"error": str(ex)})
            except (ValueError, TypeError) as ex:
                return self.reply(400, {"error": str(ex)})

        def do_GET(self):
            self.route("GET")

        def do_POST(self):
            self.route("POST")
    return H


def serve(host: str = "127.0.0.1", port: int = 8765, out: Path | None = None, deadline: float = DEADLINE,
          venue: str = "server"):
    lobby = Lobby(out, deadline, venue)
    httpd = ThreadingHTTPServer((host, port), handler(lobby))
    httpd.lobby = lobby
    return httpd
