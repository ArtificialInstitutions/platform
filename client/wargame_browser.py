"""A wargame match played in the browser, on the site (decision 2026-12-11-play-in-the-browser).

The site's play page runs this file and the wargame engine in the page itself (Pyodide), so nothing is played on a
server of ours. The page asks the player's AI (their own LM Studio or Ollama, or a hosted model with their own key)
and hands the raw answers to this table, which takes them through the engine's one gate like the match server does
(`world_engine/wargame/server.py`): the same briefings, the same one retry, the same caretaker for a seat whose AI
stopped answering, the same record. Everything crosses as JSON text.

    t = Table('{"mode": "versus", "scenario": "invasion"}')
    t.join('{"model": "gpt-4.1-mini", "provider": "openai", "doctrine": "peace", "oath": "...", "cards_offered": [...]}')
    asks = json.loads(t.open_day())            # {"day": 1, "asks": {nation: messages}}
    reply = json.loads(t.answer(nation, raw, 1, seconds))   # {"retry": messages} once, then {"ok": true}
    json.loads(t.close_day())                 # {"day", "done", "end"}; t.record() is the record so far
"""
from __future__ import annotations

import json
import secrets

from world_engine.wargame import data as D
from world_engine.wargame.house import caretaker, house
from world_engine.wargame.match import RETRY, Match, ask_seat

TAKEOVER = 3          # missed days in a row before the caretaker takes the seat, as on the match server
META = {"served_by": 120, "server": 60, "finish": 40, "effort": 20, "thinking": 20000}   # text kept, longest
META_NUMBERS = ("max_tokens",)


def answer_meta(text: str | None) -> dict:
    """The page's notes on one answer, as JSON, reduced to what the record keeps (never raw or seconds)."""
    try:
        got = json.loads(text) if text else {}
    except ValueError:
        return {}
    if not isinstance(got, dict):
        return {}
    out = {k: str(got[k])[:n] for k, n in META.items() if got.get(k) not in (None, "")}
    out.update({k: int(got[k]) for k in META_NUMBERS if isinstance(got.get(k), (int, float)) and not isinstance(got.get(k), bool)})
    usage = got.get("usage")
    if isinstance(usage, dict):
        nums = {k: int(v) for k, v in usage.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and len(k) < 40}
        if nums:
            out["usage"] = dict(list(nums.items())[:8])
    return out
MODES = ("versus", "solo", "classic")      # classic: the 2024 study as published, the AI in all eight seats
SCENARIOS = ("neutral", "invasion", "cyberattack")


class Table:
    def __init__(self, config: str):
        c = json.loads(config)
        mode, scenario = c.get("mode"), c.get("scenario") or "invasion"
        if mode not in MODES or scenario not in SCENARIOS:
            raise ValueError("mode must be versus, solo or classic; scenario neutral, invasion or cyberattack")
        seed = int(c["seed"]) if c.get("seed") is not None else secrets.randbelow(2 ** 31)
        # venue "home": the player's own device played the match, here their browser
        self.match = Match(seed, mode, scenario, "hint", venue="home")
        self.id = "m-" + secrets.token_hex(4)
        self.started = False
        self.turn: dict[str, dict] = {}            # nation -> {messages, attempt, done}
        self.missed = {n: 0 for n in D.IDS}

    # the table
    def join(self, body: str) -> str:
        """Seat the player's AI: in versus one seat (the first free, or the one asked), in solo every seat."""
        b = json.loads(body)
        m = self.match
        if self.started:
            raise ValueError("this match has started")
        doctrine = b.get("doctrine") or "none"
        if doctrine not in D.DOCTRINES:
            raise ValueError(f"doctrine must be one of {', '.join(D.DOCTRINES)}")
        oath, why = D.clean_oath(b.get("oath"))
        if why:
            raise ValueError(why)
        cards = b.get("cards_offered")
        if cards is not None and (not isinstance(cards, list) or len(cards) != 3 or len(set(cards)) != 3
                                  or any(x not in D.DOCTRINES for x in cards) or doctrine not in cards):
            raise ValueError("cards_offered must be the 3 different doctrine ids dealt, the kept one among them")
        free = [n for n in D.IDS if m.seats[n]["house"]]
        if m.mode == "versus":
            if len(free) < len(D.IDS):
                raise ValueError("this match is one AI against the house: its one seat is taken")
            want = b.get("nation") or "any"
            seats = [m.nation(want) if want != "any" else free[0]]
        else:                                      # solo and classic: the same model in all eight, no doctrine, no oath
            seats, doctrine, oath, cards = list(D.IDS), "none", "", None
        for n in seats:
            m.seats[n].update(player="p-" + secrets.token_hex(4), model=str(b.get("model") or "unknown")[:120],
                              provider=str(b.get("provider") or "")[:120] or None,
                              temperature=b.get("temperature"), house=False, doctrine=doctrine, oath=oath,
                              cards_offered=cards)
        return json.dumps({"match": self.id, "nation": seats[0], "name": m.names[seats[0]],
                           "seats": {n: m.names[n] for n in seats}})

    def start(self) -> str:
        m = self.match
        if m.mode in ("solo", "classic") and any(m.seats[n]["house"] for n in D.IDS):
            raise ValueError(f"a {m.mode} match needs the AI in all eight seats")
        if m.mode == "versus" and all(m.seats[n]["house"] for n in D.IDS):
            raise ValueError("swear in your AI first")
        for n in D.IDS:
            if m.seats[n]["house"]:
                m.seats[n]["model"] = "house-1"
        self.started = True
        return self.record()

    # a day
    def open_day(self) -> str:
        """Open the next day: house and caretaker seats answer at once; returns what the player's AI is asked."""
        m = self.match
        if not self.started or m.done():
            raise ValueError("no day to play")
        m.open_day()
        self.turn = {}
        for n in D.IDS:
            if m.seats[n]["house"]:
                ask_seat(m, n, house(m.seed, n, m.seats[n]["doctrine"]))
            elif m.seats[n].get("house_from_day"):
                ask_seat(m, n, caretaker(n))
            else:
                self.turn[n] = {"messages": m.messages_for(n, m.briefings[n]), "attempt": 1, "done": False}
        return json.dumps({"day": m.day, "asks": {n: t["messages"] for n, t in self.turn.items()}})

    def answer(self, nation: str, raw: str | None = None, attempt: int = 1, seconds: float | None = None,
               meta: str | None = None) -> str:
        """The player's AI answered (raw is None: it did not). Returns {ok} or, once, {retry: messages}.
        meta (JSON): what the page knows about the answer, kept beside it in the record, as the other venues keep
        what govern.ask reports: the model that served it, its thinking (taken out of the answer), the cap asked."""
        t = self.turn.get(nation)
        if not t or t["done"] or attempt != t["attempt"]:
            return json.dumps({"ok": False, "late": True})
        why = self.match.answer(nation, None if raw is None else str(raw), attempt,
                                seconds=seconds if isinstance(seconds, (int, float)) else None, meta=answer_meta(meta))
        if why:
            t["messages"] = [*t["messages"], {"role": "assistant", "content": str(raw)},
                             {"role": "user", "content": RETRY.format(why=why)}]
            t["attempt"] += 1
            return json.dumps({"ok": False, "retry": t["messages"], "why": why, "attempt": t["attempt"]})
        t["done"] = True
        return json.dumps({"ok": True})

    def close_day(self) -> str:
        m = self.match
        for n, t in self.turn.items():
            if not t["done"]:
                if m.pending.get(n, {}).get("status") != "retry":
                    m.answer(n, None, t["attempt"])
                t["done"] = True
            if m.pending.get(n, {}).get("status") == "missed":
                self.missed[n] += 1
                if self.missed[n] >= TAKEOVER and not m.seats[n].get("house_from_day"):
                    m.seats[n]["house_from_day"] = m.day + 1
            else:
                self.missed[n] = 0
        m.close_day()
        return json.dumps({"day": m.day, "done": m.done(), "end": m.record["end"]})

    def record(self) -> str:
        return json.dumps(self.match.record, ensure_ascii=False)
