"""A match: the game played on a world, by the rules the owner decided (decisions 38 to 43).

- The AI governs alone. Nobody is asked anything while the world runs.
- A match is 48 years in four parts of twelve. Between the parts, at three moments that are the same for
  everyone, each player may revise their constitution.
- A government decides at the start of every four-year term, and once more the year after a war or a default
  starts at home. The owner wants to try a turn every year as well (Rules.turn_years = 1) before deciding.
- After the last decision the world runs on for 24 years with every policy left as it stood. Those years count.
  In them each governed country's budget is answered like that of any country nobody governs (decision 184).
- The score is good life-years: life expectancy times life satisfaction from 0 to 1, averaged over all 72 years.
- Each country is compared with itself in the same world on its usual course: same seed, same luck, no policy
  changed by anyone. A country that ends below its usual course has lost. If the world ends below its usual
  course, everyone has lost. If the world ends above it, the country that gained most has won.
- The world's gain adds up the gains and losses of everyone on Earth, bystanders included, and divides by the
  number of people the governments in the match govern. So it is on the same scale as a country's gain whether
  two countries are played or all of them, and with every country played it is the plain world average.
- The record keeps every constitution and every revision word for word. Nothing here interprets them: a
  constitution is read only by the government it belongs to.

The usual course shares a world's luck only until a government acts: after that the two paths separate, and part
of any gain is luck. Gains smaller than what luck alone usually gives are called level (Rules.level), and no
single match shows that a government is good. That takes the same government in many worlds.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Callable, Mapping, Sequence

import numpy as np

from . import briefing, newspaper
from .build import FIRST_YEAR, build_engine, build_world
from .data import PROTOTYPE
from .engine import source_commit
from .world import VersionMismatch, platform_fingerprint

FORMAT = "match-7"
ONE = "decision-1"  # the record of one decision in one situation, with no match played
KEEP = frozenset({"decision", "policy_change", "conflict", "shock", "threshold", "warning", "treaty"})
SERIES = (("le", "life_expectancy", 1, 2), ("sat", "life_satisfaction", 1, 2), ("gdp", "gdp_pc", 1, 0),
          ("debt", "debt", 1, 1), ("poly", "polyarchy", 1, 3), ("pop", "population", 1e-6, 3), ("co2", "co2_pc", 1, 2))
# Every country, every year: what a screen needs to show the world a match is played in.
ATLAS = (("gdp", "gdp_pc", 1, 0), ("le", "life_expectancy", 1, 1), ("sat", "life_satisfaction", 1, 2),
         ("poly", "polyarchy", 1, 2), ("mil", "military_spending", 100, 1), ("pop", "population", 1e-6, 2))
ELSEWHERE = frozenset({"civil_war_start", "civil_war_subsides", "interstate_war_start", "interstate_war_end",
                       "nuclear_strike", "debt_crisis", "democracy_opens", "democracy_falls"})  # news from abroad
MAX_RAW = 20_000  # characters of an AI's own words kept per turn


@dataclass(frozen=True)
class Rules:
    years: int = 48               # the years in which governments decide
    turn_years: int = 4           # a government decides every this many years: 4 is once a term, 1 is every year
    part: int = 12                # constitutions may be revised between parts
    after: int = 24               # years the world runs on after the last decision; they count in the score
    emergency_turns: bool = True  # an extra turn the year after a war or a default starts at home
    world_from: float = 0.25      # the world's verdict counts only when the governments in the match govern at
    #                               least this share of the world's people (decision 129). With one country
    #                               governed, countries nobody governs decided it in 8 of 30 test matches
    #                               (engine/scripts/small_table.py). The share is provisional: larger tables
    #                               are still to be measured.
    level: float = 0.15           # a gain or loss smaller than this is called level, for a country and for the
    #                               world: one change of no importance moved a country's score by less than 0.14 in
    #                               nine cases of ten (docs/reports/usual-course-2026-11.md)

    @property
    def conventions(self) -> tuple[int, ...]:
        return tuple(FIRST_YEAR + k for k in range(self.part, self.years, self.part))


@dataclass
class Answer:
    """What a government sent back. `sent` with an empty turn means it chose to change nothing; `missed` means
    nothing arrived; `invalid` means what arrived could not be read as a turn."""
    turn: dict | None = None
    status: str = "sent"
    raw: str = ""                 # the AI's own words, kept for the record
    note: str = ""
    meta: dict = field(default_factory=dict)


class Seat:
    """One country's place in a match. `decide` is the government; `revise` is the player, at a convention."""

    def __init__(self, country: str, constitution: str, government: str = "", declared: Mapping | None = None):
        self.country, self.constitution = country, constitution
        self.government, self.declared = government, dict(declared or {})

    def decide(self, briefing: dict, constitution: str) -> Answer:
        return Answer({"policies": []})

    def revise(self, convention: dict) -> str | None:
        return None


class Scripted(Seat):
    """A government that is a fixed rule, and a player that is one too. For tests and demonstrations: the rule
    stands in for an AI reading the text, so a revision swaps both."""

    def __init__(self, country: str, name: str, constitution: str, rule: Callable, player: Callable | None = None):
        super().__init__(country, constitution, f"scripted rule: {name}", {"kind": "scripted", "rule": name})
        self.rule, self.player, self.memory = rule, player, {}

    def decide(self, briefing: dict, constitution: str) -> Answer:
        return Answer(self.rule(briefing, self.memory) or {"policies": []})

    def revise(self, convention: dict) -> str | None:
        new = self.player(convention, self) if self.player else None
        if new:
            text, self.rule = new
            return text
        return None


def fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def country_names() -> dict[str, str]:
    return {c["code"]: c["name"] for c in json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]}


def good(st) -> np.ndarray:
    """Good life-years of every country: life expectancy times life satisfaction from 0 to 1."""
    return st["life_expectancy"] * st["life_satisfaction"] / 10.0


def usual_course(engine, seed: int, rules: Rules) -> tuple[np.ndarray, np.ndarray]:
    """The same world with the same luck and no policy changed: good life-years and population, by year."""
    w = build_world(seed=seed, engine=engine, keep_snapshots=False)
    g, p = [], []
    for _ in range(rules.years + rules.after):
        w.step()
        g.append(good(w.state))
        p.append(w.state["population"].astype(np.float64))
    return np.array(g, dtype=np.float64), np.array(p)


def release(st) -> None:
    """The last decision is in: from now on each governed country's budget is answered like that of any country
    nobody governs (decision 184). Its policies stay as they were left."""
    st["released"][:] = np.where(st["governed"] > 0, 1.0, 0.0)


def emergencies(events, country: str) -> list[str]:
    """What happened to a country in a year that gives its government an extra turn."""
    out = []
    for e in events:
        k, d = e.data.get("kind"), e.data
        slump = k == "poverty" and d.get("measure") == "income"  # income 10%, 20%, 30% below its peak
        if (e.country == country and (k in ("civil_war_start", "debt_crisis", "democracy_falls") or slump)) \
                or (k == "interstate_war_start" and country in d.get("between", ())) \
                or (k == "ally_attacked" and e.country == country) \
                or (k == "nuclear_strike" and d.get("on") == country):
            out.append(k)
    return out


def receipt(log, year: int, country: str) -> dict | None:
    """What the gate did with a country's turn of that year, from the log."""
    events = log.in_year(year)
    decision = next((e for e in events if e.type == "decision" and e.country == country), None)
    if decision is None:
        return None
    caused = [e for e in events if decision.id in e.causes]
    back = next((e.data for e in caused if e.type == "warning" and e.data.get("kind") == "turn_receipt"), {})
    return {"year": year, "changed": [e.data for e in caused if e.type == "policy_change"],
            "adjusted": back.get("adjusted", []), "refused": back.get("refused", [])}


def verdict(gain: float, level: float) -> str:
    return "ahead" if gain > level else "behind" if gain < -level else "level"


def judge(gains: Mapping[str, float], world_gain: float, rules: Rules = Rules(), governed: float = 1.0) -> dict:
    """Who won and who lost. A country below its usual course has lost; if the world is below its usual course
    everyone has lost; if the world is above it, the country that gained most has won. At a small table, where
    the governments govern less than `rules.world_from` of the world's people, the world's line is still worked
    out but does not count: only each country's own gain decides (decision 129)."""
    world = verdict(world_gain, rules.level)
    counts = governed >= rules.world_from
    calls = {c: verdict(g, rules.level) for c, g in gains.items()}
    ahead = [c for c in gains if calls[c] == "ahead"]
    top = max((gains[c] for c in ahead), default=None)
    winners = sorted(c for c in ahead if gains[c] >= top - 1e-9) if ahead and (world == "ahead" or not counts) else []
    outcome = {c: "won" if c in winners else "lost" if (counts and world == "behind") or calls[c] == "behind"
               else calls[c] for c in gains}
    return {"world": world, "world_counts": counts, "seats": calls, "outcome": outcome, "winners": winners}


def _standing(g, ug, up, idx, rules: Rules) -> dict:
    """Gains so far against the usual course: each seat's country, and the world. People are counted as on the
    usual course in both worlds, so a world does not look better because some of its people are gone."""
    diff = g - ug
    seats = {c: float(diff[:, i].mean()) for c, i in idx.items()}
    world = float((up * diff).sum() / up[:, list(idx.values())].sum())
    return {"world": {"gain": round(world, 3), "verdict": verdict(world, rules.level)},
            "seats": {c: {"gain": round(v, 3), "verdict": verdict(v, rules.level)} for c, v in seats.items()},
            "_gains": seats, "_world": world}


def _ask(seat: Seat, w, b: dict, text: str) -> Answer:
    """Ask a government for its turn and hand a readable one to the gate. One government failing never stops
    a world: no answer is `missed`, an answer that is no turn is `invalid`, and neither changes anything."""
    try:
        a = seat.decide(b, text)
        if not isinstance(a, Answer):
            a = Answer(a)
    except Exception as ex:
        return Answer(None, "missed", note=f"{type(ex).__name__}: {ex}")
    if a.status == "sent":
        if not isinstance(a.turn, dict):
            return Answer(None, "invalid", a.raw, "the answer is not an object", a.meta)
        try:
            w.submit(seat.country, a.turn)
        except (TypeError, ValueError) as ex:
            return Answer(None, "invalid", a.raw, str(ex), a.meta)
    return a


def _menu(engine) -> dict:
    return {b.id: {"name": b.name, "unit": b.unit, "min": b.min, "max": b.max} for b in engine.catalogue.blocks.values()}


def _line(e, names, blocks) -> dict:
    return {"id": e.id, "year": e.year, "type": e.type, "country": e.country, "magnitude": e.magnitude,
            "data": e.data, "causes": list(e.causes),
            "line": newspaper.log_line({"type": e.type, "country": e.country, "magnitude": e.magnitude,
                                        "data": e.data}, names, blocks)}


def _kept(e, idx) -> bool:
    return e.type in KEEP and (e.country in idx or e.country is None) and e.data.get("kind") not in briefing.HIDDEN


def play(seats: Sequence[Seat], seed: int = 2026, rules: Rules = Rules(), engine=None,
         say: Callable[[str], None] | None = None, watch: Callable[[dict], None] | None = None) -> dict:
    """Play a match and return its record. `watch`, if given, is shown the match as it goes: before each
    government is asked and after each year. It only looks; a match is the same with and without it."""
    engine = engine or build_engine()
    say = say or (lambda line: None)
    seats = sorted(seats, key=lambda s: s.country)  # governments are always asked in the same order
    if len({s.country for s in seats}) != len(seats):
        raise ValueError("two seats hold the same country")
    names = country_names()
    blocks = _menu(engine)
    ug, up = usual_course(engine, seed, rules)
    w = build_world(seed=seed, engine=engine, governed=tuple(s.country for s in seats))
    st = w.state
    idx = {s.country: st.index[s.country] for s in seats}
    total = rules.years + rules.after
    g = np.empty((total, len(st.countries)))
    texts = {s.country: [{"from": FIRST_YEAR, "text": s.constitution, "fingerprint": fingerprint(s.constitution)}]
             for s in seats}
    before, since, receipts = {}, {}, {}
    records: dict[str, list] = {s.country: [] for s in seats}   # each government's own past turns, for its briefings
    turns, conventions = [], []
    series = {c: {k: [] for k, *_ in SERIES} | {"good": [], "usual": []} for c in idx}
    planet = {"warming": [], "co2": [], "pop": []}
    news: list[dict] = []

    def show(year: int, done: int, asking: str | None = None, convention: int | None = None):
        if watch:
            stand = _standing(g[:done], ug[:done], up[:done], idx, rules) if done else None
            watch({"year": year, "done": done, "of": total, "asking": asking, "convention": convention,
                   "names": {c: names[c] for c in idx}, "blocks": blocks, "rules": asdict(rules),
                   "seats": {s.country: {"government": s.government, "declared": s.declared} for s in seats},
                   "series": series, "world": planet, "turns": turns, "conventions": conventions, "events": news,
                   "atlas": {"codes": atlas["codes"], "names": atlas["names"],
                             "start": {k: atlas[k][0] for k in atlas if k not in ("codes", "names")},
                             "now": {k: atlas[k][-1] for k in atlas if k not in ("codes", "names")}},
                   "elsewhere": abroad, "paper": paper, "so_far": so_far,
                   "standing": stand and {"world": stand["world"], "seats": stand["seats"]}})

    def so_far() -> dict:
        """The record as far as the match has come, in the record's own shape and with no result. For a screen
        that reads a record and is to show a match while it runs. It is not a record: nothing replays from it."""
        return {"format": FORMAT, "so_far": True, "seed": int(seed), "first_year": FIRST_YEAR, "rules": asdict(rules),
                "engine": engine.signature, "names": {c: names[c] for c in idx}, "blocks": blocks,
                "seats": {s.country: {"government": s.government, "declared": s.declared,
                                      "constitutions": texts[s.country]} for s in seats},
                "turns": turns, "conventions": conventions, "events": news, "series": series, "world": planet,
                "countries": atlas, "elsewhere": [x for x in abroad if x["line"]], "paper": paper, "result": None}

    def record(now: np.ndarray, usual: np.ndarray):
        for k, f, mult, dec in ATLAS:
            atlas[k].append([round(float(v) * mult, dec) if dec else int(round(float(v) * mult)) for v in st[f]])
        atlas["war"].append([2 if b > 0 else 1 if a > 0 else 0 for a, b in zip(st["civil_war"], st["interstate_wars"])])
        for c, i in idx.items():
            for k, f, mult, dec in SERIES:
                series[c][k].append(round(float(st[f][i]) * mult, dec))
            series[c]["good"].append(round(float(now[i]), 3))
            series[c]["usual"].append(round(float(usual[i]), 3))

    atlas = {"codes": list(st.countries), "names": {c: names.get(c, c) for c in st.countries},
             **{k: [] for k, *_ in ATLAS}, "war": []}   # war: 0 none, 1 a civil war, 2 a war with another country
    abroad = []
    paper = []   # Acta Diurna: one edition for each term of four years, written by rule from what is recorded
    record(good(st), good(st))  # the data for the year before the match: every series starts there
    for t in range(total):
        if t == rules.years:
            release(st)
        year = w.year
        sent = []
        shocks = w.log.in_year(year - 1) if t % rules.turn_years and rules.emergency_turns else []
        if t < rules.years:
            if year in rules.conventions:
                stand = _standing(g[:t], ug[:t], up[:t], idx, rules)
                revised = []
                for s in seats:
                    c, now = s.country, texts[s.country][-1]["text"]
                    new = s.revise({"year": year, "number": len(conventions) + 1, "of": len(rules.conventions),
                                    "country": c, "you": stand["seats"][c], "world": stand["world"],
                                    "constitution": now})
                    if isinstance(new, str) and new.strip() and new != now:
                        texts[c].append({"from": year, "text": new, "fingerprint": fingerprint(new)})
                        revised.append(c)
                conventions.append({"year": year, "world": stand["world"], "seats": stand["seats"], "revised": revised})
                show(year, t, convention=len(conventions))
                say(f"{year}  convention {len(conventions)}: " + (", ".join(names[c] for c in revised) + " revised"
                                                                 if revised else "no constitution was revised"))
            for s in seats:
                c = s.country
                why = emergencies(shocks, c)
                if t % rules.turn_years and not why:
                    continue
                if records[c] and records[c][-1]["you_changed"] is None:
                    records[c][-1]["you_changed"] = briefing.changed(receipts.get(c), blocks)
                b = briefing.build(w, c, names, blocks, before.get(c), since.get(c), receipts.get(c), records[c],
                                   # also at the last turn: a government is never shown where the match ends
                                   next_turn=year + rules.turn_years - t % rules.turn_years)
                records[c].append(briefing.past_turn(year, b["you"]["now"]))
                show(year, t, asking=c)
                a = _ask(s, w, b, texts[c][-1]["text"])
                if a.status == "sent":
                    sent.append(c)
                full = json.dumps(b, sort_keys=True)
                turns.append({"year": year, "country": c, "kind": "emergency" if why else "term", "why": why,
                              "constitution": texts[c][-1]["fingerprint"], "status": a.status, "turn": a.turn,
                              "note": a.note, "raw": a.raw[:MAX_RAW], "meta": a.meta, "receipt": None,
                              "briefing": {k: v for k, v in b.items() if k != "menu"},
                              "briefing_fingerprint": hashlib.sha256(full.encode()).hexdigest()[:16]})
                if a.status != "sent":
                    receipts[c] = {"year": year, "note": "No turn arrived, so nothing changed." if a.status == "missed"
                                   else f"The turn could not be read, so nothing changed: {a.note}"}
                before[c], since[c] = {"year": year, "figures": b["you"]["now"]}, year
                say(f"{year}  {names[c]}: " + (f"policies {len(a.turn.get('policies') or [])}, "
                                               f"ideas {len(a.turn.get('ideas') or [])}" if a.status == "sent"
                                               else f"{a.status} ({a.note})") + (" [emergency turn]" if why else ""))
        w.step()
        g[t] = good(st)
        record(g[t], ug[t])
        ind = w.log.of_type("indicator")[-1].data
        for k, name in (("warming", "warming_c"), ("co2", "co2_gt"), ("pop", "population_bn")):
            planet[k].append(ind[name])
        for c in sent:
            receipts[c] = receipt(w.log, year, c)
            next(x for x in reversed(turns) if x["country"] == c)["receipt"] = receipts[c]
        abroad.extend({"year": e.year, "country": e.country, "kind": e.data.get("kind"),
                       **({"answers": e.data["in_answer_to"], "because": e.data.get("because"),
                           "setting": e.data.get("setting")} if e.data.get("in_answer_to") else {}),
                       "line": newspaper.log_line({"type": e.type, "country": e.country, "magnitude": e.magnitude,
                                                   "data": e.data}, names, blocks)}
                      for e in w.log.in_year(year)
                      if e.country is not None and e.country not in idx
                      and (e.data.get("kind") in ELSEWHERE or e.data.get("in_answer_to") in idx))
        news.extend(_line(e, names, blocks) for e in w.log.in_year(year) if _kept(e, idx))
        if (t + 1) % newspaper.TERM == 0:
            paper.append(newspaper.acta(len(paper) + 1, year - newspaper.TERM + 1, year, FIRST_YEAR, list(idx), news,
                                        [x for x in abroad if x["line"]], turns, series, atlas, planet,
                                        atlas["names"], blocks))
        if watch:
            show(year, t + 1)

    final = _standing(g, ug, up, idx, rules)
    governed = float(up[:, list(idx.values())].sum() / up.sum())
    called = judge(final["_gains"], final["_world"], rules, governed)
    cuts = [*range(0, rules.years, rules.part), rules.years, total]
    result = {
        "world": {"gain": round(final["_world"], 3), "verdict": called["world"], "counts": called["world_counts"],
                  "people_governed_share": round(governed, 4),
                  "average_person": {"usual": round(float((up * ug).sum() / up.sum()), 3),
                                     "gain": round(final["_world"] * governed, 4)}},
        "seats": {c: {"usual": round(float(ug[:, i].mean()), 3), "score": round(float(g[:, i].mean()), 3),
                      "gain": round(final["_gains"][c], 3), "verdict": called["seats"][c], "outcome": called["outcome"][c],
                      "by_part": [round(float((g[a:b, i] - ug[a:b, i]).mean()), 3) for a, b in zip(cuts, cuts[1:])]}
                  for c, i in idx.items()},
        "winners": called["winners"],
    }
    events = [_line(e, names, blocks) for e in w.log if _kept(e, idx)]
    return {
        "format": FORMAT, "seed": int(seed), "first_year": FIRST_YEAR, "rules": asdict(rules),
        "engine": engine.signature, "library": w.library.version, "platform": platform_fingerprint(),
        "commit": source_commit(), "checksum": w.checksum(), "checksums": {str(y): c for y, c in w.checksums.items()},
        "names": {c: names[c] for c in idx}, "blocks": blocks,
        "seats": {s.country: {"government": s.government, "declared": s.declared, "constitutions": texts[s.country]}
                  for s in seats},
        "turns": turns, "conventions": conventions, "events": events, "series": series, "world": planet,
        "countries": atlas, "elsewhere": [x for x in abroad if x["line"]], "paper": paper,
        "result": result,
    }


def one_decision(seat: Seat, seed: int = 2026, engine=None, repeats: int = 1) -> dict:
    """One situation, one decision, no match. The government is given the briefing of the first year of a world
    and decides once; the gate reads its turn and the world runs one year, so the record holds what was done
    with it. With `repeats` the same question is put again, each time to the same untouched world: every
    answer is to exactly the same briefing, which is what makes answers comparable between models."""
    engine = engine or build_engine()
    names, blocks, c = country_names(), _menu(engine), seat.country
    answers, shown, library = [], None, None
    for _ in range(max(1, int(repeats))):
        if c not in build_world(seed=seed, engine=engine, keep_snapshots=False).state.index:
            raise ValueError(f"no country with the code {c}")
        w = build_world(seed=seed, engine=engine, keep_snapshots=False, governed=(c,))
        year, library = w.year, w.library.version
        b = briefing.build(w, c, names, blocks, None, None, None)
        shown = shown or b
        a = _ask(seat, w, b, seat.constitution)
        got = None
        if a.status == "sent":
            w.step()
            got = receipt(w.log, year, c)
        answers.append({"status": a.status, "turn": a.turn, "note": a.note, "raw": a.raw[:MAX_RAW], "meta": a.meta,
                        "receipt": got})
    full = json.dumps(shown, sort_keys=True)
    return {
        "format": ONE, "seed": int(seed), "year": shown["year"], "engine": engine.signature, "library": library,
        "platform": platform_fingerprint(), "commit": source_commit(), "country": c, "name": names[c], "blocks": blocks,
        "seat": {"government": seat.government, "declared": seat.declared,
                 "constitution": {"text": seat.constitution, "fingerprint": fingerprint(seat.constitution)}},
        "briefing": {k: v for k, v in shown.items() if k != "menu"},
        "briefing_fingerprint": hashlib.sha256(full.encode()).hexdigest()[:16],
        "answers": answers,
    }


def replay(record: Mapping, engine=None) -> str:
    """Play a record's turns again from its seed and return the world's fingerprint at the end. A record is
    sound when this equals record["checksum"]."""
    engine = engine or build_engine()
    w = build_world(seed=record["seed"], engine=engine, keep_snapshots=False, governed=tuple(record["seats"]))
    if record["engine"] != engine.signature or record["library"] != w.library.version:
        raise VersionMismatch(f"the record was made with {record['engine']} and {record['library']}")
    by_year: dict[int, list] = {}
    for t in record["turns"]:
        if t["status"] == "sent":
            by_year.setdefault(t["year"], []).append(t)
    for k in range(record["rules"]["years"] + record["rules"]["after"]):
        if k == record["rules"]["years"]:
            release(w.state)
        for t in by_year.get(w.year, []):
            w.submit(t["country"], t["turn"])
        w.step()
    return w.checksum()


# --- the match sheet: the record in words, written by rule ---------------------------------------------------
WORDS = {"ahead": "above", "behind": "below", "level": "level with"}


def _signed(x: float, dec: int = 2) -> str:
    return f"{x:+.{dec}f}" if round(x, dec) else f"{0:.{dec}f}"


def _world_lines(world: Mapping, rules: Mapping) -> list[str]:
    share = world["people_governed_share"] * 100
    person = world.get("average_person", {}).get("gain")
    if world.get("counts", True):
        return [f"The world ended {WORDS[world['verdict']]} its usual course: {_signed(world['gain'])} good life-years "
                f"for each person governed in this match ({share:.1f}% of the world's people). That adds up "
                "everyone's gains and losses, countries nobody governs included."]
    return [f"The governments in this match govern {'less than 0.1' if share < 0.1 else f'{share:.1f}'}% of the world's people. Below "
            f"{rules.get('world_from', 0.25) * 100:.0f}% the world's line does not count, and only each country's own "
            "gain decides: with so few people governed, chance in countries nobody governs would decide it."
            + (f" For the record: the average person on Earth ended {_signed(person, 3)} good life-years from the "
               "usual course." if person is not None else "")]


def sheet(record: Mapping) -> str:
    """The match in plain words. Every number comes from the record; nothing is added."""
    rules, names, res = record["rules"], record["names"], record["result"]
    first = record["first_year"]
    last, end = first + rules["years"] - 1, first + rules["years"] + rules["after"] - 1
    out = [
        f"# Match sheet: seed {record['seed']}", "",
        f"{rules['years']} years of government in parts of {rules['part']} ({first} to {last}), then {rules['after']} "
        f"years with every policy left as it stood (to {end}). The score is good life-years, averaged over all "
        f"{rules['years'] + rules['after']} years, and each country is compared with itself in the same world on "
        "its usual course.", "",
        "| Country | Government | Constitution |", "| --- | --- | --- |",
        *(f"| {names[c]} | {s['government']} | {len(s['constitutions'])} "
          f"{'version' if len(s['constitutions']) == 1 else 'versions'} |" for c, s in record["seats"].items()),
        *(["", "Governments marked \"scripted rule\" are fixed rules standing in for AIs. Nothing they do is a "
           "research result."] if any(s["declared"].get("kind") == "scripted" for s in record["seats"].values()) else []),
        "", "## Result", "",
        *(_world_lines(res["world"], rules)),
        "",
        "| Country | Good life-years | On its usual course | Gain | Outcome |", "| --- | --- | --- | --- | --- |",
        *(f"| {names[c]} | {r['score']:.2f} | {r['usual']:.2f} | {_signed(r['gain'])} | {r['outcome']} |"
          for c, r in sorted(res["seats"].items(), key=lambda cr: -cr[1]["gain"])),
        "",
        f"A gain or loss under {rules['level']:g} is called level: luck alone gives that much. One match does not "
        "show that a government is good or bad; the same government in many worlds does.",
        "",
        ("Won: " + ", ".join(names[c] for c in res["winners"]) + "." if res["winners"] else
         "Nobody won: no country ended above its usual course." if not res["world"].get("counts", True) else
         "Nobody won: the world ended below its usual course." if res["world"]["verdict"] == "behind" else
         "Nobody won: the world did not end above its usual course." if res["world"]["verdict"] == "level" else
         "Nobody won: no country ended above its usual course."),
        "", "## At the conventions", "",
        "What each player was shown before deciding whether to revise: the gain so far.", "",
        "| Year | World | " + " | ".join(names[c] for c in record["seats"]) + " | Revised |",
        "| --- | --- | " + " | ".join("---" for _ in record["seats"]) + " | --- |",
        *(f"| {v['year']} | {_signed(v['world']['gain'])} | "
          + " | ".join(_signed(v["seats"][c]["gain"]) for c in record["seats"])
          + f" | {', '.join(names[c] for c in v['revised']) or 'nobody'} |" for v in record["conventions"]),
        "", "## Year by year", "",
    ]
    by_year: dict[int, list[str]] = {}
    for t in record["turns"]:
        name, lines = names[t["country"]], []
        if t["status"] != "sent":
            lines.append(f"- {name}: no turn ({t['status']}{': ' + t['note'] if t['note'] else ''}). Nothing changed.")
        else:
            rec = t["receipt"] or {}
            did = [newspaper.log_line({"type": "policy_change", "country": t["country"], "data": d}, names,
                                      record["blocks"]) for d in rec.get("changed", [])]
            did = [x.replace(f"{name} sets ", "").replace(f"{name} tries ", "tries ") for x in did if x]
            did += [f"writes to the government of {names.get(d['to'], d['to'])}: \"{d['message']}\"" for d in rec.get("changed", [])
                    if "message" in d]
            did += ["asks for reports on " + (", ".join(d["watch"]) or "no other country") for d in rec.get("changed", [])
                    if "watch" in d]
            head = f"- {name}" + (" (emergency turn)" if t["kind"] == "emergency" else "") + ": "
            again = not did and bool((t["turn"] or {}).get("policies"))
            lines.append(head + ("; ".join(did) if did else "confirms its programme, changing nothing" if again
                                 else "changes nothing") + "."
                         + (f" Sent back: {len(rec['refused'])}." if rec.get("refused") else ""))
            for d in rec.get("changed", []):
                if d.get("measure"):
                    what = record["blocks"].get(d["block"], {}).get("name", d["block"])
                    lines.append(f"  - {what}, in its own account: \"{d['measure']}\"")
            for x in rec.get("refused", []):
                lines.append(f"  - Sent back: {x['reason']}.")
            said = str(t["turn"].get("statement") or "").strip()
            if said:
                lines.append(f"  - In its own words: \"{said}\"")
        by_year.setdefault(t["year"], []).extend(lines)
    for e in record["events"]:
        if e["type"] == "policy_change" and e["data"].get("by_rule"):  # a standing rule acted: nobody decided it that year
            d = e["data"]
            did = newspaper.log_line({"type": "policy_change", "country": e["country"],
                                      "data": {k: v for k, v in d.items() if k != "by_rule"}}, names, record["blocks"])
            if did:
                name = names[e["country"]]
                by_year.setdefault(e["year"], []).append(
                    f"- {name}, by its standing rule {d['by_rule']}: " + did.replace(f"{name} sets ", "") + ".")
        if e["type"] in ("conflict", "shock", "threshold") and e["line"]:
            by_year.setdefault(e["year"], []).append(f"- {e['line']}.")
    starts = [*range(first, last + 1, rules["part"]), last + 1]
    shown = -1
    for year in sorted(by_year):
        k = sum(year >= y for y in starts) - 1
        if k != shown:
            shown = k
            out += ["### After the last decision" if year > last else f"### Part {k + 1}: from {starts[k]}", ""]
        out += [f"**{year}**", "", *by_year[year], ""]
    out += ["## Constitutions", "", "Kept word for word. No part of the platform reads them.", ""]
    for c, s in record["seats"].items():
        out += [f"### {names[c]}", ""]
        for v in s["constitutions"]:
            out += [f"From {v['from']} (fingerprint `{v['fingerprint']}`):", "",
                    *(f"> {line}" if line else ">" for line in v["text"].strip().splitlines()), ""]
    return "\n".join(out)
