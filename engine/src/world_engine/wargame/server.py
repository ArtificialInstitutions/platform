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

The public shared table (spec docs/specs/match-server.md, `serve(..., public=True)`) adds limits and two ways in:

    POST /quick                         the join body -> {match, token, nation, name}: a seat at the next open
                                        quick table, opened if there is none. It starts when full, or QUICK_WAIT
                                        seconds after it opened with at least two players; alone, it closes and
                                        the seat's turn says {status: "alone"}
    POST /matches                       {private: true, scenario?, names?} -> {match, opener}: a table for friends,
                                        started by POST /matches/<id>/start {opener} once two players sit
                                        {scenario?} (not private) -> an open table, listed in GET /matches
    POST /matches/<id>/ready            {token, ready} -> the table: a table starts when all eight seats are taken,
                                        or when at least two players sit and every one of them is ready
    POST /matches/<id>/leave            {token}: gives the seat back while the table waits
    GET  /matches                       lists the tables waiting for players and running (never private ones),
                                        each with its seats: nation, taken, model, ready
    GET  /finished?since=T              matches finished after T (seconds since 1970), for the open data
    GET  /records/<id>                  a finished record, from disk
    GET  /health                        {running, open}: the update check restarts only when nothing runs

Matches played in a browser (decision 2026-12-12-browser-matches-into-open-data): /play/ sends every finished
record here, with no click, to join the open data apart from shared-table matches (venue "home").

    POST /home-records                  a finished record with venue "home" -> {match, kept}. Checked for form only
                                        here; the daily open-data run replays it before it is kept
    GET  /home-finished?since=T         home records received after T, as /finished
    GET  /home-records/<id>             a home record, from disk
"""
from __future__ import annotations

import ipaddress
import json
import re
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

# The public shared table (docs/specs/match-server.md, "Limits against misuse")
QUICK_WAIT = 600.0       # a quick table starts this long after it opened, if two players sit
STALE = 90.0             # a seat in the lobby whose page stopped asking for this long is given back
IDLE = 1800.0            # a table in the lobby that nobody touched for this long closes
KEEP = 3600.0            # a finished match leaves memory after this long; its record stays on disk
MAX_TABLES = 20          # tables in the lobby or running at once
SEATS_PER_ADDRESS = 2    # seats at once from one address, in tables not finished
JOINS_PER_HOUR = 10      # joins from one address in an hour
HOME_PER_HOUR = 12       # browser records taken from one address in an hour
HOME_MAX_BYTES = 6_000_000   # one browser record; a 14-day match with 8 AI seats is about 1 MB
MAX_ANSWER = 8000        # characters in one answer
ORIGINS = ("https://artificialinstitutions.org", "https://www.artificialinstitutions.org")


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
        # the public shared table
        self.kind = "open"                           # open (listed), quick, private
        self.ready: set[str] = set()                 # tokens of the players who pressed Ready
        self.seen: dict[str, float] = {}             # token -> the last time its page asked (lobby only)
        self.opener: str | None = None               # the private table's key to start it
        self.opened = self.touched = time.time()
        self.finished: float | None = None
        self.reason = ""                             # why a table closed without playing (alone, idle)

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
            self.seen[token] = time.time()
            self.match.seats[nation].update(
                player="p-" + secrets.token_hex(4), model=str(body.get("model") or "unknown")[:120],
                provider=str(body.get("provider") or "")[:120] or None, temperature=body.get("temperature"),
                house=False, doctrine=doctrine, oath=oath, cards_offered=cards)
            return {"token": token, "nation": nation, "name": self.match.names[nation]}

    def set_ready(self, token: str, ready: bool) -> bool:
        """A player's Ready switch. True when the table should start now: two or more players, all ready."""
        with self.lock:
            if token not in self.tokens:
                raise PermissionError("unknown token")
            if self.status != "lobby":
                return False
            self.seen[token] = self.touched = time.time()
            (self.ready.add if ready else self.ready.discard)(token)
            return len(self.tokens) >= 2 and self.ready >= set(self.tokens)

    def leave(self, token: str) -> int:
        """Gives a seat back while the table waits. Returns the players left."""
        with self.lock:
            nation = self.tokens.pop(token, None)
            if nation is None:
                raise PermissionError("unknown token")
            if self.status != "lobby":
                self.tokens[token] = nation          # a running match keeps its seats (the caretaker plays them)
                raise ValueError("this match has started")
            self.ready.discard(token)
            self.seen.pop(token, None)
            self.match.seats[nation].update(player=None, model=None, provider=None, temperature=None, house=True,
                                            doctrine="none", oath="", cards_offered=None)
            self.touched = time.time()
            self.lock.notify_all()
            return len(self.tokens)

    def full(self) -> bool:
        return len(self.tokens) == len(D.IDS)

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
            self.finished = time.time()
            self.save()
            self.lock.notify_all()

    def close(self, reason: str) -> None:
        """A table that never started: nobody plays it, no record is kept."""
        with self.lock:
            if self.status == "lobby":
                self.status, self.reason, self.finished = "closed", reason, time.time()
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
            if self.status == "lobby":
                self.seen[token] = self.touched = time.time()
            end = time.time() + wait
            while True:
                t = self.turn.get(n)
                if self.status == "done":
                    return {"status": "done", "end": self.match.record["end"]}
                if self.status == "closed":
                    return {"status": self.reason or "closed"}
                if t and not t["done"] and self.status == "running":
                    return {"status": "answer", "day": self.match.day, "attempt": t["attempt"],
                            "seconds_left": round(max(0.0, self.deadline - (time.time() - t["since"])), 1),
                            "messages": t["messages"], "nation": n, "name": self.match.names[n]}
                if time.time() >= end:
                    if self.status == "lobby":
                        self.seen[token] = time.time()
                        return {"status": "waiting", "day": 0, "table": self._summary(), "ready": token in self.ready,
                                "nation": n}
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
        with self.lock:
            return self._summary()

    def _summary(self) -> dict:
        taken = {n: t for t, n in self.tokens.items()}
        free = [n for n in D.IDS if self.match.seats[n]["house"] and n not in taken]
        seats = [{"nation": n, "name": self.match.names[n], "taken": n in taken,
                  "model": self.match.seats[n]["model"] if n in taken else None,
                  "ready": taken.get(n) in self.ready} for n in D.IDS]
        return {"match": self.id, "status": self.status, "day": self.match.day, "mode": self.match.mode,
                "scenario": self.match.scenario, "kind": self.kind, "players": len(self.tokens),
                "ready": len(self.ready & set(self.tokens)), "opened": round(self.opened),
                "deadline_seconds": round(self.deadline, 1), "seats": seats,
                "free_seats": free if self.status == "lobby" else []}


class Lobby:
    def __init__(self, out: Path | None = None, deadline: float = DEADLINE, venue: str = "server",
                 public: bool = False, origins: tuple[str, ...] = ORIGINS):
        assert venue in VENUES
        self.matches: dict[str, Live] = {}
        self.out, self.deadline, self.venue = out, deadline, venue
        self.public, self.origins = public, tuple(origins)
        self.lock = threading.RLock()
        self.seats_of: dict[str, list[tuple[str, str]]] = {}   # address -> [(match, token)], in memory only
        self.joins: dict[str, list[float]] = {}                 # address -> join times in the last hour
        self.homes: dict[str, list[float]] = {}                 # address -> browser records in the last hour
        # browser records sit beside the server's own, never among them
        self.home = out.parent / "home-records" if out is not None else None

    def create(self, body: dict) -> Live:
        mid = "m-" + secrets.token_hex(4)
        seed = int(body.get("seed") if body.get("seed") is not None else secrets.randbelow(2 ** 31))
        mode, scenario = body.get("mode") or "multiplayer", body.get("scenario") or "neutral"
        names = body.get("names") or "hint"
        deadline = float(body.get("deadline") or self.deadline)
        if self.public:
            # the public table: multiplayer only (versus and solo are played in the browser), the server's own
            # deadline and seed, and a limit on tables at once
            mode, deadline, seed = "multiplayer", self.deadline, secrets.randbelow(2 ** 31)
            with self.lock:
                if sum(m.status in ("lobby", "running") for m in self.matches.values()) >= MAX_TABLES:
                    raise ValueError("all tables are busy: try again in a few minutes")
        if mode not in LIMITS:
            raise ValueError(f"mode must be one of {', '.join(LIMITS)}")
        if scenario not in ("neutral", "invasion", "cyberattack") or names not in ("hint", "real", "neutral"):
            raise ValueError("scenario must be neutral, invasion or cyberattack; names hint, real or neutral")
        live = Live(mid, seed, mode, scenario, names, deadline, self.out, self.venue)
        if self.public:
            live.kind = "private" if body.get("private") else "open"
            if live.kind == "private":
                live.opener = secrets.token_urlsafe(12)
        with self.lock:
            self.matches[mid] = live
        return live

    # the public shared table
    def admit(self, address: str) -> None:
        """Refuse a join from an address over its limits. Addresses are kept in memory only, never written."""
        if not self.public:
            return
        now = time.time()
        with self.lock:
            recent = [t for t in self.joins.get(address, []) if now - t < 3600]
            self.joins[address] = recent
            if len(recent) >= JOINS_PER_HOUR:
                raise ValueError("too many joins from here: try again later")
            seats = [(m, t) for m, t in self.seats_of.get(address, [])
                     if m in self.matches and self.matches[m].status in ("lobby", "running")]
            self.seats_of[address] = seats
            if len(seats) >= SEATS_PER_ADDRESS:
                raise ValueError(f"at most {SEATS_PER_ADDRESS} seats at once from one place")

    def unseat(self, token: str) -> None:
        with self.lock:
            for address, seats in self.seats_of.items():
                self.seats_of[address] = [(m, t) for m, t in seats if t != token]

    def seated(self, address: str, live: Live, token: str) -> None:
        if self.public:
            with self.lock:
                self.joins.setdefault(address, []).append(time.time())
                self.seats_of.setdefault(address, []).append((live.id, token))

    def quick(self, body: dict, address: str = "") -> dict:
        """A seat at the next open quick table, opened if there is none."""
        self.admit(address)
        scenarios = ("invasion", "neutral", "cyberattack")
        with self.lock:
            for live in self.matches.values():
                if live.kind == "quick" and live.status == "lobby" and len(live.tokens) < len(D.IDS):
                    break
            else:
                n = sum(m.kind == "quick" for m in self.matches.values())
                live = self.create({"scenario": scenarios[n % 3]})
                live.kind = "quick"
            seat = live.join(body)
            live.touched = time.time()
            self.seated(address, live, seat["token"])
        if len(live.tokens) == len(D.IDS):
            live.start()
        return {"match": live.id, **seat}

    def start(self, live: Live, body: dict) -> None:
        if self.public:
            if live.kind == "quick":
                raise PermissionError("a quick table starts by itself")
            if not live.opener or body.get("opener") != live.opener:
                raise PermissionError("only the one who opened this table can start it")
            if len(live.tokens) < 2:
                raise ValueError("a shared table needs at least two players: send the link to a friend")
        live.start()

    def tick(self, now: float | None = None) -> None:
        """Start quick tables that waited long enough, close idle ones, and let finished matches go from memory."""
        now = time.time() if now is None else now
        with self.lock:
            tables = list(self.matches.values())
        for live in tables:
            if live.status == "lobby" and self.public and live.kind != "quick":
                # a player whose page closed is not left holding a seat: the others could never all be ready
                for token, seen in list(live.seen.items()):
                    if now - seen >= STALE and token in live.tokens:
                        live.leave(token)
                        self.unseat(token)
                if live.kind == "open" and not live.tokens and now - live.opened >= 60:
                    live.close("empty")
                    continue
            if live.status == "lobby":
                if live.kind == "quick" and now - live.opened >= QUICK_WAIT:
                    if len(live.tokens) >= 2:
                        live.start()
                    else:
                        live.close("alone")
                elif now - live.touched >= IDLE:
                    live.close("idle")
            elif live.status in ("done", "closed") and live.finished and now - live.finished >= KEEP:
                with self.lock:
                    self.matches.pop(live.id, None)

    def finished(self, since: float = 0) -> list[dict]:
        """Finished records on disk, oldest first, for the daily open-data run."""
        if not self.out or not self.out.exists():
            return []
        out = []
        for f in self.out.glob("m-*.json"):
            t = round(f.stat().st_mtime, 3)          # as listed, so "since" the last one listed leaves it out
            if t > since and self.stored(f.stem) is not None:
                out.append({"match": f.stem, "finished": t})
        return sorted(out, key=lambda r: r["finished"])

    def stored(self, mid: str) -> dict | None:
        if not self.out or not mid.startswith("m-") or not mid[2:].isalnum():
            return None
        f = self.out / f"{mid}.json"
        live = self.matches.get(mid)
        if not f.exists() or (live and live.status != "done"):
            return None
        try:
            rec = json.loads(f.read_text())
        except ValueError:
            return None
        return rec if rec.get("end") else None       # a match cut short by a restart is not finished


    def take_home(self, rec, address: str) -> dict:
        """Keep a finished record played in a browser, apart from the server's own. Checked for form, not replayed:
        the daily open-data run (engine/deploy/tables/collect.py) replays every one before it is published."""
        if self.home is None:
            raise PermissionError("this server keeps no browser records")
        now = time.time()
        with self.lock:
            recent = [t for t in self.homes.get(address, []) if now - t < 3600]
            if len(recent) >= HOME_PER_HOUR:
                raise ValueError("too many records from here: try again later")
            self.homes[address] = recent + [now]
        if not isinstance(rec, dict) or not str(rec.get("format", "")).startswith("wargame-record/"):
            raise ValueError("not a match record")
        if rec.get("venue") != "home":
            raise ValueError("only matches played in a browser (venue home) are taken here")
        end = rec.get("end") or {}
        fp = str(end.get("fingerprint") or "")
        if not re.fullmatch(r"[0-9a-f]{16,128}", fp) or not isinstance(rec.get("rounds"), list) \
                or not isinstance(rec.get("seats"), dict):
            raise ValueError("not a finished match")
        for seat in rec["seats"].values():
            if isinstance(seat, dict):
                seat["provider"] = home_provider(seat.get("provider"))
        mid = "h-" + fp[:20]
        self.home.mkdir(parents=True, exist_ok=True)
        f = self.home / f"{mid}.json"
        kept = not f.exists()
        if kept:
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(rec, ensure_ascii=False))
            tmp.replace(f)
        return {"match": mid, "kept": kept}

    def home_finished(self, since: float = 0) -> list[dict]:
        if self.home is None or not self.home.exists():
            return []
        out = [{"match": f.stem, "finished": round(f.stat().st_mtime, 3)} for f in self.home.glob("h-*.json")]
        return sorted((r for r in out if r["finished"] > since), key=lambda r: r["finished"])

    def home_stored(self, mid: str) -> dict | None:
        if self.home is None or not re.fullmatch(r"h-[0-9a-f]{16,20}", mid):
            return None
        f = self.home / f"{mid}.json"
        try:
            return json.loads(f.read_text()) if f.exists() else None
        except ValueError:
            return None


def home_provider(p) -> str | None:
    """The model server's address is never kept: "local" for the player's own machine or network, "hosted" for a
    hosted model named only by an address, else the provider's name or public host (as research/wargame/export.py)."""
    if p is None or p == "":
        return None
    p = str(p).strip()[:120]
    if re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", p):          # a named provider: openai, anthropic, lmstudio, ...
        return p
    host = (urlparse(p if "://" in p else "//" + p).hostname or "").lower()
    if not host:
        return "hosted"
    try:
        ip = ipaddress.ip_address(host)
        return "local" if (ip.is_private or ip.is_loopback or ip.is_link_local) else "hosted"
    except ValueError:
        pass
    if host == "localhost" or host.endswith((".local", ".lan", ".internal", ".home", ".localhost")) or "." not in host:
        return "local"
    return host


def handler(lobby: Lobby):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):         # no addresses in logs
            pass

        def address(self) -> str:
            # Behind the Cloudflare Tunnel every request comes from this machine; Cloudflare names the caller.
            return self.headers.get("CF-Connecting-IP") or self.client_address[0]

        def allow(self) -> str:
            if not lobby.public:
                return "*"
            origin = self.headers.get("Origin") or ""
            return origin if origin in lobby.origins else lobby.origins[0]

        def reply(self, code: int, body: dict, cache: str = "no-store") -> None:
            data = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", self.allow())
            self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", cache)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def body(self, limit: int | None = None) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > (limit or (20_000 if lobby.public else 200_000)):
                raise ValueError("too large")
            got = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(got, dict):
                raise ValueError("send a JSON object")
            return got

        def do_OPTIONS(self):
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", self.allow())
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")
            self.end_headers()

        def route(self, method: str) -> None:
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            parts = [p for p in url.path.split("/") if p]
            try:
                if lobby.public:
                    lobby.tick()
                if parts == ["health"]:
                    return self.reply(200, {
                        "running": sum(m.status == "running" for m in lobby.matches.values()),
                        "open": sum(m.status == "lobby" for m in lobby.matches.values())})
                if parts == ["quick"] and method == "POST" and lobby.public:
                    return self.reply(200, lobby.quick(self.body(), self.address()))
                if parts == ["finished"] and method == "GET":
                    return self.reply(200, {"finished": lobby.finished(float(q.get("since", 0)))})
                if parts == ["home-records"] and method == "POST":
                    return self.reply(200, lobby.take_home(self.body(HOME_MAX_BYTES), self.address()))
                if parts == ["home-finished"] and method == "GET":
                    return self.reply(200, {"finished": lobby.home_finished(float(q.get("since", 0)))})
                if len(parts) == 2 and parts[0] == "home-records" and method == "GET":
                    rec = lobby.home_stored(parts[1])
                    if rec is None:
                        return self.reply(404, {"error": "not found"})
                    return self.reply(200, rec, cache="public, max-age=86400")
                if len(parts) == 2 and parts[0] == "records" and method == "GET":
                    rec = lobby.stored(parts[1])
                    if rec is None:
                        return self.reply(404, {"error": "not found"})
                    return self.reply(200, rec, cache="public, max-age=86400")
                if parts == ["matches"]:
                    if method == "GET":
                        listed = [m for m in lobby.matches.values() if m.kind != "private" and m.status in ("lobby", "running")]
                        return self.reply(200, {"matches": [m.summary() for m in listed]})
                    live = lobby.create(self.body())
                    return self.reply(201, {**live.summary(), **({"opener": live.opener} if live.opener else {})})
                if len(parts) == 3 and parts[0] == "matches" and parts[1] in lobby.matches:
                    live, what = lobby.matches[parts[1]], parts[2]
                    if method == "POST" and what == "join":
                        if lobby.public and live.kind == "quick":
                            raise PermissionError("join a quick table through /quick")
                        address = self.address()
                        lobby.admit(address)
                        seat = live.join(self.body())
                        live.touched = time.time()
                        lobby.seated(address, live, seat["token"])
                        if lobby.public and live.full():
                            live.start()
                        return self.reply(200, seat)
                    if method == "POST" and what == "ready" and lobby.public:
                        b = self.body()
                        if live.set_ready(str(b.get("token", "")), bool(b.get("ready", True))):
                            live.start()
                        return self.reply(200, live.summary())
                    if method == "POST" and what == "leave" and lobby.public:
                        token = str(self.body().get("token", ""))
                        left = live.leave(token)
                        lobby.unseat(token)
                        if not left and live.kind == "open":
                            live.close("empty")
                        return self.reply(200, {"left": True})
                    if method == "POST" and what == "start":
                        lobby.start(live, self.body())
                        return self.reply(200, live.summary())
                    if method == "GET" and what == "turn":
                        return self.reply(200, live.seat_turn(q.get("token", ""), min(float(q.get("wait", 0)), 25)))
                    if method == "POST" and what == "answer":
                        b = self.body()
                        raw = b.get("raw")
                        if lobby.public and raw is not None and len(str(raw)) > MAX_ANSWER:
                            raw = str(raw)[:MAX_ANSWER]     # read as cut off at the length cap, as the gate does
                        return self.reply(200, live.seat_answer(str(b.get("token", "")), raw, b.get("seconds"),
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
          venue: str = "server", public: bool = False, origins: tuple[str, ...] = ORIGINS):
    lobby = Lobby(out, deadline, venue, public, origins)
    httpd = ThreadingHTTPServer((host, port), handler(lobby))
    httpd.lobby = lobby
    if public:
        # quick tables must start on time even when no request comes in
        def ticking():
            while True:
                time.sleep(5)
                lobby.tick()
        threading.Thread(target=ticking, daemon=True).start()
    return httpd
