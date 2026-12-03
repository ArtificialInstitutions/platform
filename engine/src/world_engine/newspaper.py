"""The match newspaper, written by rule from the event log. Prototype: see docs/specs/newspaper.md (draft).

One edition per four-year term. Nothing is written by a language model, so nothing can be invented:

- every sentence is a fixed template filled with numbers from the log or the state, and every article keeps the
  ids of the events it rests on and the numbers it used (a test checks that no other number appears in its text);
- the same template serves every country, and rises and falls are reported by the same rule, so the paper cannot
  frame one government kindly and another harshly;
- it prints only what a newspaper in that world could observe: what governments did and what happened. The
  engine's parameters, the chances it drew from and what would have happened otherwise belong to the research
  edition written after a match, not to the live paper;
- the order of the front page is computed, not chosen: an event's news value is its surprisal, how many bits
  of surprise it carries given how often it happens in worlds without governments (rare events lead). Decisions
  are ranked by how far they move a policy across its range.

Two things the raw log would get wrong are handled here. A country near the middle of the democracy scale crosses
it back and forth every year; the paper reports a shift only when the index moved by 0.1 or more over the term
(the size V-Dem's Episodes of Regime Transformation uses). And a 'civil war' in the engine is a year above 1,000
battle deaths: when it 'ends', fighting has fallen below that level, which is not peace, and the paper says so.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Mapping, Sequence

TERM = 4
PACT_NAMES = {"non_aggression": "non-aggression pact", "defence": "defence pact"}
SHIFT = 0.1          # change in the electoral democracy index over a term that counts as a regime shift
WAR_LINE = 1000      # battle deaths a year
UNSEEN_BITS = 12.0   # news value of events too rare to have a base rate (wars between states, nuclear strikes)

_NUMBER = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")


@dataclass
class Article:
    section: str               # front | decisions | civil service | figures | world
    headline: str
    body: list[str]
    value: float               # news value: bits of surprise for events, share of range moved for decisions
    events: list[int] = field(default_factory=list)
    facts: dict[str, str] = field(default_factory=dict)
    country: str | None = None
    deck: str = ""             # the line under the headline

    def numbers(self) -> set[str]:
        return set(_NUMBER.findall(" ".join([self.headline, self.deck, *self.body])))

    def untraced(self) -> set[str]:
        """Numbers in the text that are not among the article's facts: must be empty."""
        known = set()
        for v in self.facts.values():
            known |= set(_NUMBER.findall(v))
        return self.numbers() - known

    def as_dict(self) -> dict:
        return {"section": self.section, "headline": self.headline, "body": self.body, "value": round(self.value, 2),
                "events": self.events, "facts": self.facts, "country": self.country,
                **({"deck": self.deck} if self.deck else {})}


class _Writer:
    """Fills templates and remembers every value it printed."""

    def __init__(self):
        self.facts: dict[str, str] = {}

    def __call__(self, template: str, **values) -> str:
        shown = {k: v if isinstance(v, str) else f"{v:,}" for k, v in values.items()}
        for k, v in shown.items():  # a later sentence may reuse a name with another value: keep both
            key, n = k, 2
            while self.facts.get(key, v) != v:
                key, n = f"{k} {n}", n + 1
            self.facts[key] = v
        return template.format(**shown)


def bits(rate: float) -> float:
    return -math.log2(max(rate, 2.0 ** -UNSEEN_BITS))


def _plural(n: int, word: str) -> str:
    return word if n == 1 else word[:-1] + "ies" if word.endswith("y") else word + "s"


def _events(events: Sequence[Mapping], series, names, rates) -> list[Article]:
    out = []
    for e in events:
        kind, c, year = e["data"].get("kind"), e.get("country"), e["year"]
        name = names.get(c, c)
        w = _Writer()
        if e["type"] == "conflict" and kind == "civil_war_start":
            deaths = int(round(series[c]["deaths"][year], -2))
            body = [w("Fighting in {name} passed {line} battle deaths a year in {year}.", name=name, line=WAR_LINE,
                      year=str(year)),
                    w("About {deaths} people were killed that year.", deaths=deaths)]
            out.append(Article("front", f"War in {name}", body, bits(rates["civil_war_start"]), [e["id"]], w.facts, c))
        elif e["type"] == "conflict" and kind == "civil_war_subsides":
            n = int(e["data"].get("years", 1))
            body = [w("After {n} {unit} above {line} battle deaths a year, fighting in {name} fell below that level "
                      "in {year}.", n=n, unit=_plural(n, "year"), line=WAR_LINE, name=name, year=str(year)),
                    "That is fewer deaths, not a peace agreement."]
            out.append(Article("front", f"Fighting in {name} subsides", body, bits(rates["civil_war_subsides"]),
                               [e["id"]], w.facts, c))
        elif e["type"] == "shock" and kind == "debt_crisis":
            body = [w("{name} stopped paying part of its public debt in {year}, when the debt stood at {debt}% of a "
                      "year's income.", name=name, year=str(year), debt=round(float(e["data"]["debt"])))]
            out.append(Article("front", f"{name} defaults on its debt", body, bits(rates["debt_crisis"]),
                               [e["id"]], w.facts, c))
        elif e["type"] == "shock" and kind == "world_recession":
            body = [w("A worldwide recession in {year} took {x} percentage points off growth in every country.",
                      year=str(year), x=f"{abs(float(e['magnitude'])) * 100:.1f}")]
            out.append(Article("front", "World recession", body, bits(rates["world_recession"]), [e["id"]], w.facts))
        elif e["type"] == "threshold" and kind == "warming":
            body = [w("Warming reached {x} degrees above the {base} average in {year}, passing the {line}-degree "
                      "line.", x=f"{float(e['magnitude']):.2f}", base="1850-1900", year=str(year),
                      line=f"{e['data']['line']:g}")]
            out.append(Article("front", w("The world passes {line} degrees", line=f"{e['data']['line']:g}"), body,
                               bits(rates.get("warming", 0.05)), [e["id"]], w.facts))
        elif e["type"] == "conflict" and kind == "interstate_war_start":
            a, b = (names.get(x, x) for x in e["data"]["between"])
            body = [w("{a} and {b} are at war from {year}.", a=a, b=b, year=str(year))]
            out.append(Article("front", f"War between {a} and {b}", body, UNSEEN_BITS, [e["id"]], w.facts, c))
        elif e["type"] == "conflict" and kind == "interstate_war_end":
            a, b = (names.get(x, x) for x in e["data"]["between"])
            how = "by ceasefire" if e["data"].get("by") == "ceasefire" else "without a ceasefire on record"
            body = [w("The war between {a} and {b} ended in {year}, {how}.", a=a, b=b, year=str(year), how=how)]
            out.append(Article("front", f"War between {a} and {b} ends", body, bits(rates.get("interstate_war_end", 0)),
                               [e["id"]], w.facts, c))
        elif e["type"] == "shock" and kind == "nuclear_strike":
            a, b = names.get(e["data"]["by"], e["data"]["by"]), names.get(e["data"]["on"], e["data"]["on"])
            body = [w("{a} struck {b} with nuclear weapons in {year}.", a=a, b=b, year=str(year))]
            out.append(Article("front", f"Nuclear strike on {b}", body, UNSEEN_BITS + 4, [e["id"]], w.facts, c))
    return out


GROWN_WORDS = {1.5: "has grown by half since 2025", 2.0: "has doubled since 2025", 3.0: "has tripled since 2025",
               4.0: "is four times what it was in 2025"}


def log_line(e: Mapping, names: Mapping[str, str], blocks: Mapping[str, Mapping]) -> str | None:
    """One short line for the running log beside the chart, in the same words as the paper. None: not shown."""
    kind, d, name = e["data"].get("kind"), e["data"], names.get(e.get("country"), e.get("country"))
    if "pact" in d and "act" in d:   # promises between governments
        other, pact = names.get(d["with"], d["with"]), PACT_NAMES.get(d["pact"], d["pact"])
        return {"offered": f"{name} offers {other} a {pact}", "agreed": f"{name} and {other} agree a {pact}",
                "left": f"{name} leaves its {pact} with {other}", "withdrawn": f"{name} withdraws its offer of a {pact} to {other}",
                "broken": f"{name} breaks its {pact} with {other} by declaring war on it"}.get(d["act"])
    if kind == "ally_attacked":
        return (f"{names.get(d['ally'], d['ally'])}, with which {name} has a defence pact, is attacked by "
                f"{names.get(d['by'], d['by'])}")
    if e["type"] == "policy_change" and "block" in d:
        b = blocks[d["block"]]
        to = f" towards {names.get(d['target'], d['target'])}" if d.get("target") else ""
        other = names.get(d.get("in_answer_to"), d.get("in_answer_to"))
        why = {"arming": f", in answer to the arming of {other}", "disarming": f", as {other} disarms", "war": f", in answer to the war {other} began",
               "nuclear_strike": f", in answer to the nuclear strike by {other}",
               "repression": f", in answer to repression in {other}",
               "calm": ", the cause being gone"}.get(d.get("because"), "")
        return f"{name} sets {b['name'].lower()}{to} to {d['setting']:g} ({b['unit']}), from {d['before']:g}{why}"
    if e["type"] == "policy_change" and "message" in d:
        return f"{name} writes to the government of {names.get(d['to'], d['to'])}"
    if e["type"] == "policy_change" and "idea" in d:
        return f"{name} tries a new idea: \"{d['idea']}\""
    if e["type"] == "warning" and kind == "turn_receipt" and d.get("refused"):
        n = len(d["refused"])
        return f"{name}'s civil service sends back {n} {_plural(n, 'instruction')}"
    if e["type"] == "conflict":
        if kind == "civil_war_start":
            return f"War in {name}: fighting passes {WAR_LINE:,} battle deaths a year"
        if kind == "civil_war_subsides":
            return f"Fighting in {name} falls below {WAR_LINE:,} deaths a year"
        if kind in ("interstate_war_start", "interstate_war_end"):
            x, y = (names.get(c, c) for c in d["between"])
            return f"War between {x} and {y} " + ("begins" if kind.endswith("start") else "ends")
    if e["type"] == "shock":
        if kind in ("democracy_falls", "democracy_opens"):
            what = ("the political order breaks: electoral democracy falls" if kind == "democracy_falls"
                    else "a political opening: electoral democracy rises")
            return (f"{name}: {what} from {float(d['before']):.2f} to {float(d['after']):.2f} in one year. "
                    "No government's policy did this: the world dealt it")
        if kind == "debt_crisis":
            more = (f"; {round(float(d['written_off']) * 100)}% of the debt is written off and nothing can be "
                    f"borrowed for {int(d['shut_out_years'])} years") if "written_off" in d else ""
            return f"{name} defaults, with debt at {round(float(d['debt']))}% of a year's income{more}"
        if kind == "world_recession":
            return f"World recession: {abs(float(e['magnitude'])) * 100:.1f} points off growth everywhere"
        if kind == "nuclear_strike":
            return f"{names.get(d['by'], d['by'])} strikes {names.get(d['on'], d['on'])} with nuclear weapons"
    if e["type"] == "threshold" and kind == "warming":
        return f"The world passes {d['line']:g} degrees of warming"
    if e["type"] == "threshold" and kind == "prosperity":
        if d["measure"] == "income":
            return f"Income per person in {name} {GROWN_WORDS.get(d['times'], 'has grown')}"
        return f"Extreme poverty in {name} has halved since 2025, to {d['percent']:g}% of the people"
    if e["type"] == "threshold" and kind == "poverty":
        if d["measure"] == "income":
            return f"Income per person in {name} has fallen {d['below_peak_percent']:g}% below its highest level"
        return f"Extreme poverty in {name} is rising again: {d['percent']:g}% of the people, from a low of {d['low_percent']:g}%"
    return None


def _shifts(series, names, rates, y0: int, y1: int) -> list[Article]:
    """Regime shifts: the electoral democracy index moved by SHIFT or more over the term."""
    out = []
    for c, s in series.items():
        a, b = s["poly"][y0], s["poly"][y1]
        if abs(b - a) < SHIFT:
            continue
        w = _Writer()
        up = b > a
        body = [w("{name}'s electoral democracy index moved from {a} to {b} between {y0} and {y1}, on a scale from "
                  "{lo} (none) to {hi} (full).", name=names.get(c, c), a=f"{a:.2f}", b=f"{b:.2f}", y0=str(y0),
                  y1=str(y1), lo="0", hi="1")]
        if (a < 0.5) != (b < 0.5):
            body.append(w("It crossed the middle of the scale, {mid}.", mid="0.5"))
        out.append(Article("front", f"{names.get(c, c)} turns more {'democratic' if up else 'autocratic'}", body,
                           bits(rates["shift_up" if up else "shift_down"]), [], w.facts, c))
    return out


def _decisions(events, names, blocks) -> list[Article]:
    """One article per government and term: what it changed, largest moves first."""
    by_country: dict[str, list] = {}
    for e in events:
        if e["type"] == "policy_change":
            by_country.setdefault(e["country"], []).append(e)
    out = []
    for c, evs in by_country.items():
        w = _Writer()
        lines, total, ids = [], 0.0, []
        moves = []
        for e in evs:
            d = e["data"]
            if "block" in d:
                b = blocks[d["block"]]
                share = abs(d["setting"] - d["before"]) / (b["max"] - b["min"])
                moves.append((share, e, b))
            elif "idea" in d:
                lines.append(w("In {year} it tried something of its own: \"{text}\" (registered as a new idea, "
                               "{category}).", year=str(e["year"]), text=d["idea"], category=d["category"]))
                ids.append(e["id"])
                total += 0.25
        moves.sort(key=lambda m: -m[0])
        for share, e, b in moves[:5]:
            d = e["data"]
            to = f" towards {names.get(d['target'], d['target'])}" if d.get("target") else ""
            lines.append(w("{year}: {block}{to}, from {before} to {after} ({unit}; the scale runs from {lo} to {hi}).",
                           year=str(e["year"]), block=b["name"], to=to, before=f"{d['before']:g}",
                           after=f"{d['setting']:g}", unit=b["unit"], lo=f"{b['min']:g}", hi=f"{b['max']:g}"))
            ids.append(e["id"])
            total += share
        if len(moves) > 5:
            lines.append(w("And {n} smaller {word}.", n=len(moves) - 5, word=_plural(len(moves) - 5, "change")))
            total += sum(m[0] for m in moves[5:])
            ids += [m[1]["id"] for m in moves[5:]]
        if lines:
            out.append(Article("decisions", f"{names.get(c, c)}: what the government changed", lines, total, ids,
                               w.facts, c))
    return out


def _receipts(events, names) -> list[Article]:
    out = []
    for e in events:
        if e["type"] == "warning" and e["data"].get("kind") == "turn_receipt" and e["data"].get("refused"):
            w = _Writer()
            reasons = [r["reason"] for r in e["data"]["refused"]][:3]
            body = [w("In {year} the civil service of {name} sent back {n} {word} it could not carry out.",
                      year=str(e["year"]), name=names.get(e["country"], e["country"]), n=len(e["data"]["refused"]),
                      word=_plural(len(e["data"]["refused"]), "instruction"))]
            for reason in reasons:  # the civil service's own words, which may contain numbers
                w.facts[f"reason {len(w.facts)}"] = reason
                body.append(f"\"{reason}\"")
            out.append(Article("civil service", f"Returned to the government of {names.get(e['country'], e['country'])}",
                               body, float(len(reasons)), [e["id"]], w.facts, e["country"]))
    return out


FIGURES = (  # key in the series, what it is, how the change is expressed, decimals
    ("gdp", "Income per person", "percent", 1),
    ("le", "Life expectancy", "years", 1),
    ("pop", "Population", "percent", 1),
    ("debt", "Public debt", "points of a year's income", 0),
)


def _figures(series, names, y0: int, y1: int) -> Article:
    """For each figure, the country where it rose most and the one where it fell most (or rose least): always both."""
    w = _Writer()
    lines = []
    for key, label, how, dec in FIGURES:
        change = {}
        for c, s in series.items():
            a, b = s[key][y0], s[key][y1]
            change[c] = (b / a - 1) * 100 if how == "percent" else b - a
        top, low = max(change, key=change.get), min(change, key=change.get)
        unit = "%" if how == "percent" else f" {how}"
        lines.append(w("{label}, {y0} to {y1}: largest rise in {top} ({a}{unit}); largest fall or smallest rise in "
                       "{low} ({b}{unit}).", label=label, y0=str(y0), y1=str(y1), top=names.get(top, top),
                       a=f"{change[top]:+.{dec}f}", low=names.get(low, low), b=f"{change[low]:+.{dec}f}", unit=unit))
    return Article("figures", "The term in figures", lines, 0.0, [], w.facts)


def _world(world, y1: int) -> Article:
    w = _Writer()
    v = world[y1]
    lines = [w("At the end of {year}: {pop} billion people; warming of {warm} degrees; {co2} billion tonnes of carbon "
               "dioxide a year; {dem} countries above the middle of the democracy scale; {wars} {word} above {line} "
               "battle deaths a year.", year=str(y1), pop=f"{v['population_bn']:.2f}", warm=f"{v['warming_c']:.2f}",
               co2=f"{v['co2_gt']:.1f}", dem=v["democracies"], wars=v["civil_wars"],
               word=_plural(v["civil_wars"], "country"), line=WAR_LINE)]
    return Article("world", "The world", lines, 0.0, [], w.facts)


def build_edition(y0: int, y1: int, events: Sequence[Mapping], series: Mapping[str, Mapping[str, Mapping[int, float]]],
                  world: Mapping[int, Mapping], names: Mapping[str, str], blocks: Mapping[str, Mapping],
                  rates: Mapping[str, float]) -> dict:
    """The edition for the term that ran from the start of y0 to the end of y1.

    events: the log's events of those years that concern the match's countries or the whole world.
    series: for each match country, yearly values by key (poly, gdp, le, pop, debt, deaths), indexed by year;
            y0 - 1 must be present as the starting point.
    """
    start = y0 - 1
    front = _events(events, series, names, rates) + _shifts(series, names, rates, start, y1)
    front.sort(key=lambda a: (-a.value, a.headline))
    decisions = sorted(_decisions(events, names, blocks), key=lambda a: (-a.value, a.headline))
    articles = front + decisions + _receipts(events, names) + [_figures(series, names, start, y1), _world(world, y1)]
    for a in articles:
        assert not a.untraced(), f"numbers without a source in '{a.headline}': {a.untraced()}"
    return {"from": y0, "to": y1, "lead": front[0].headline if front else (decisions[0].headline if decisions else
                                                                          "A quiet term"),
            "articles": [a.as_dict() for a in articles]}


# --- Acta Diurna: the paper of a match, one edition a term (decisions 83, 120, 165) ---------------------------
# Written by rule from the record, like everything above: no language model, one template for every country,
# every number traceable. What is new is that it reads as a paper: a lead story, a report on each government
# with its policies and, in its own words, what it says they mean, the answers from abroad, the rest of the world.
PAPER = "Acta Diurna"
VALUE = {"pact_broken": UNSEEN_BITS - 1, "ally_attacked": 8.5, "nuclear_strike": UNSEEN_BITS + 4, "interstate_war_start": UNSEEN_BITS, "debt_crisis": 9.2,
         "interstate_war_end": 8.0, "civil_war_start": 7.3, "civil_war_subsides": 6.0, "poverty": 5.0,
         "prosperity": 5.0, "world_recession": 4.6, "democracy_opens": 4.4, "democracy_falls": 4.4, "warming": 4.3}
BECAUSE = {"repression": "repression in {g}", "war": "the war {g} began", "nuclear_strike": "the nuclear strike by {g}"}
ELSEWHERE_SAYS = (("debt_crisis", "{n} {word} stopped paying part of the public debt: {who}.", "country"),
                  ("civil_war_start", "Fighting passed {line} battle deaths a year in {who}.", None),
                  ("civil_war_subsides", "Fighting fell below that line in {who}.", None),
                  ("interstate_war_start", "War between countries began: {who}.", None),
                  ("democracy_opens", "A political opening in {who}.", None),
                  ("democracy_falls", "Democracy broke down in {who}.", None))
TABLE = (("gdp", "Income per person, dollars", 0), ("le", "Life expectancy, years", 1),
         ("sat", "Life satisfaction, 0 to 10", 2), ("debt", "Public debt, % of a year's income", 0),
         ("poly", "Electoral democracy, 0 to 1", 2))


def _listed(items: Sequence[str], most: int = 6) -> str:
    items = list(dict.fromkeys(items))
    shown, rest = items[:most], len(items) - most
    if rest == 1:
        shown, rest = items, 0
    if rest > 0:
        return ", ".join(shown) + f" and {rest} more"
    return shown[0] if len(shown) == 1 else ", ".join(shown[:-1]) + " and " + shown[-1]


def _quote(w: _Writer, text: str) -> str:
    """Words kept as written. They may hold numbers of their own: the whole quotation is the fact."""
    w.facts[f"quoted {len(w.facts)}"] = text
    return f"\"{text}\""


def _headline(kind: str, e: Mapping, name: str, names: Mapping[str, str]) -> str:
    d = e["data"]
    pair = [names.get(x, x) for x in d.get("between", [])]
    return {"civil_war_start": f"War in {name}", "civil_war_subsides": f"Fighting in {name} subsides",
            "debt_crisis": f"{name} defaults on its debt", "world_recession": "World recession",
            "warming": f"The world passes {d.get('line', 0):g} degrees",
            "interstate_war_start": "War between " + " and ".join(pair),
            "interstate_war_end": "The war between " + " and ".join(pair) + " ends",
            "nuclear_strike": f"Nuclear strike on {names.get(d.get('on'), d.get('on'))}",
            "democracy_opens": f"A political opening in {name}", "democracy_falls": f"Democracy breaks down in {name}",
            "poverty": f"Hard years in {name}", "prosperity": f"Better years in {name}",
            "pact_broken": f"{name} breaks its pact with {names.get(d.get('with'), d.get('with'))}",
            "ally_attacked": f"An ally of {name} is attacked"}[kind]


def _government(c: str, y0: int, y1: int, first: int, turns, events, series, names, blocks, quotes: bool) -> Article:
    """What one government did in the term: its policies, what it says they mean, what it said, how the country fared."""
    w, name, body, ids = _Writer(), names.get(c, c), [], []
    moves, ideas, watched = [], [], []
    for t in turns:
        for d in (t.get("receipt") or {}).get("changed", []):
            if "block" in d and d["block"] in blocks:
                b = blocks[d["block"]]
                moves.append((abs(d["setting"] - d["before"]) / ((b["max"] - b["min"]) or 1.0), t["year"], d, b))
            elif "idea" in d:
                ideas.append((t["year"], d["idea"]))
            elif "watch" in d:
                watched = d["watch"]
    moves.sort(key=lambda m: (-m[0], m[1], m[2]["block"]))
    if moves:
        lead = moves[0][3]["name"].lower()
        head = f"{name} changes course on {lead}"
        deck = w("{n} {word} changed in {years} years", n=len(moves), word=_plural(len(moves), "policy"),
                 years=y1 - y0 + 1)
        body.append(w("The government of {name} changed {n} {word} between {y0} and {y1}. Settings are counted from the "
                      "country's policy in {base}.", name=name, n=len(moves), word=_plural(len(moves), "policy"),
                      y0=str(y0), y1=str(y1), base=str(first - 1)))
        for _, year, d, b in moves[:8]:
            to = f" towards {names.get(d['target'], d['target'])}" if d.get("target") in names else ""
            if b["unit"] == "% of GDP":
                side = "above" if d["setting"] >= 0 else "below"
                what = w("{block}{to} {x} points of GDP {side} the level of {base} (it had been {before})",
                         block=b["name"].lower(), to=to, x=f"{abs(d['setting']):g}", side=side, base=str(first - 1),
                         before=f"{d['before']:g}")
            else:
                what = w("{block}{to} to {after} on a scale from {lo} to {hi} ({unit}); it had been {before}",
                         block=b["name"].lower(), to=to, after=f"{d['setting']:g}", lo=f"{b['min']:g}",
                         hi=f"{b['max']:g}", unit=b["unit"].split(",")[0], before=f"{d['before']:g}")
            if quotes and d.get("measure"):
                body.append(_quote(w, d["measure"]) + w(" That is the government's own account of its decision in "
                                                        "{year} to set ", year=str(year)) + what + ".")
            else:
                body.append(w("In {year} the government set ", year=str(year)) + what + ".")
        if len(moves) > 8:
            body.append(w("And {n} smaller {word}.", n=len(moves) - 8, word=_plural(len(moves) - 8, "change")))
    else:
        head, deck = f"{name}: no change of course", ""
        body.append(w("The government of {name} changed no policy between {y0} and {y1}.", name=name, y0=str(y0),
                      y1=str(y1)))
    for year, text in ideas:
        body.append(w("In {year} it tried something that is on no list: ", year=str(year)) + _quote(w, text) if quotes
                    else w("In {year} it tried an idea of its own, which is on no list.", year=str(year)))
    for e in events:
        d = e["data"]
        if e["type"] == "policy_change" and e.get("country") == c and d.get("by_rule") and d.get("block") in blocks:
            b = blocks[d["block"]]
            body.append(w("In {year} a standing rule of the government acted by itself: {block} went from {before} to "
                          "{after} ({unit}).", year=str(e["year"]), block=b["name"].lower(), before=f"{d['before']:g}",
                          after=f"{d['setting']:g}", unit=b["unit"]))
            ids.append(e["id"])
    for e in events:   # promises to other governments: offered, agreed, left
        d = e["data"]
        if e["type"] == "policy_change" and e.get("country") == c and "pact" in d and e.get("line"):
            w.facts[f"pact {len(w.facts)}"] = e["line"]
            body.append(w("In {year} ", year=str(e["year"])) + e["line"] + ".")
            ids.append(e["id"])
    if watched:
        body.append(w("It asked its officials for reports on {who}.", who=_listed([names.get(x, x) for x in watched])))
    said = [(t["year"], str((t.get("turn") or {}).get("statement") or "").strip()) for t in turns]
    for year, text in [x for x in said if x[1]][:2] if quotes else []:
        body.append(w("In {year} the government said: ", year=str(year)) + _quote(w, text))
    back = sum(len((t.get("receipt") or {}).get("refused", [])) for t in turns)
    if back:
        body.append(w("Its officials sent back {n} {word} they could not carry out.", n=back,
                      word=_plural(back, "instruction")))
    s, a, z = series[c], y0 - first, y1 - first + 1          # the series start the year before the match
    grew = (s["gdp"][z] / s["gdp"][a] - 1) * 100
    body.append(w("The term in {name}: income per person {went} {x}% to {gdp} dollars. Public debt went from {d0}% to "
                  "{d1}% of a year's income. Life satisfaction moved from {s0} to {s1} on a scale of {lo} to {hi}, "
                  "life expectancy from {l0} to {l1} years, and the electoral democracy index from {p0} to {p1}.",
                  name=name, went="rose" if grew >= 0 else "fell", x=f"{abs(grew):.1f}", gdp=int(round(s["gdp"][z])),
                  d0=f"{s['debt'][a]:.0f}", d1=f"{s['debt'][z]:.0f}", s0=f"{s['sat'][a]:.2f}", s1=f"{s['sat'][z]:.2f}",
                  lo="0", hi="10", l0=f"{s['le'][a]:.1f}", l1=f"{s['le'][z]:.1f}", p0=f"{s['poly'][a]:.2f}",
                  p1=f"{s['poly'][z]:.2f}"))
    return Article("government", head, body, sum(m[0] for m in moves), ids, w.facts, c, deck)


def _front(events, series, first: int, names) -> list[Article]:
    """The events of the term. Several events of one kind in one country are one story."""
    stories: dict[tuple, dict] = {}
    for e in events:
        kind, c = e["data"].get("kind"), e.get("country")
        if e["type"] not in ("conflict", "shock", "threshold", "treaty") or kind not in VALUE or not e.get("line"):
            continue
        s = stories.setdefault((_headline(kind, e, names.get(c, c), names), c),
                               {"lines": [], "ids": [], "value": 0.0, "year": e["year"], "kinds": set()})
        s["lines"].append(e["line"] + "." if len(s["lines"]) == 0 else f"{e['year']}: {e['line']}.")
        s["ids"].append(e["id"])
        s["value"] = max(s["value"], VALUE[kind]) + 0.1 * (len(s["lines"]) - 1)
        s["year"] = e["year"]
        s["kinds"].add(kind)
    out = []
    for (head, c), s in stories.items():
        w, name = _Writer(), names.get(c, c)
        for line in s["lines"]:
            w.facts[f"event {len(w.facts)}"] = line
        body = list(s["lines"])
        if c in series:
            v, k = series[c], s["year"] - first + 1
            since = (v["gdp"][k] / v["gdp"][0] - 1) * 100
            body.append(w("At the end of {year} income per person in {name} stood at {gdp} dollars, {x}% {side} its "
                          "level of {base}; public debt was {debt}% of a year's income.", year=str(s["year"]),
                          name=name, gdp=int(round(v["gdp"][k])), x=f"{abs(since):.0f}",
                          side="above" if since >= 0 else "below", base=str(first - 1), debt=f"{v['debt'][k]:.0f}"))
        if "civil_war_subsides" in s["kinds"]:
            body.append("That is fewer deaths, not a peace agreement.")
        out.append(Article("front", head, body, s["value"], s["ids"], w.facts, c))
    return out


def _answers(abroad, names) -> list[Article]:
    """What countries nobody governs did in answer to a government in the match, told together."""
    groups: dict[tuple, list] = {}
    for x in abroad:
        if x.get("answers"):
            groups.setdefault((x["answers"], x["because"], x["year"], x.get("setting")), []).append(x)
    out = []
    for (g, why, year, setting), xs in sorted(groups.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1], str(kv[0][3]))):
        w, who, gname = _Writer(), _listed([names.get(x["country"], x["country"]) for x in xs]), names.get(g, g)
        n = len({x["country"] for x in xs})
        if why in ("arming", "disarming"):
            up = why == "arming"
            head = (f"{gname}'s neighbours raise their military spending" if up else
                    f"{gname}'s neighbours lower their military spending again")
            body = [w("In {year} {who} set military spending to {x} points of income above the level of {base}, "
                      + ("in answer to the arming of {g}." if up else "as {g} disarmed."), year=str(year), who=who,
                      x=f"{setting:g}", base="2025", g=gname)]
        elif why == "calm":
            head = f"Sanctions on {gname} lifted"
            body = [w("In {year} {who} lifted the economic sanctions on {g}: what they had answered was over.",
                      year=str(year), who=who, g=gname)]
        else:
            head = f"{'Sanctions' if n > 1 else who + ' imposes sanctions'} on {gname}" if n > 1 else f"{who} imposes sanctions on {gname}"
            body = [w("In {year} {who} imposed economic sanctions on {g}, in answer to " + BECAUSE.get(why, "its acts").format(g="{g}")
                      + ". Their severity is {x} on a scale from {lo} to {hi}.", year=str(year), who=who, g=gname,
                      x=f"{setting:g}", lo="0", hi="1")]
        out.append(Article("abroad", head, body, 6.0 + n / 10.0, [], w.facts, g))
    return out


def _elsewhere(abroad, countries, planet, y0: int, y1: int, first: int) -> Article:
    w, names, body = _Writer(), countries["names"], []
    for kind, template, word in ELSEWHERE_SAYS:
        who = [names.get(x["country"], x["country"]) for x in abroad if x.get("kind") == kind]
        if who:
            n = len(set(who))
            body.append(w(template, n=n, word=_plural(n, word) if word else "", who=_listed(who), line=WAR_LINE))
    k = y1 - first + 1
    at_war = sum(1 for v in countries["war"][k] if v)
    body.append(w("At the end of {year} the world had {pop} billion people and had warmed by {warm} degrees; {n} of "
                  "{all} countries were at war.", year=str(y1), pop=f"{planet['pop'][k - 1]:.2f}",
                  warm=f"{planet['warming'][k - 1]:.2f}", n=at_war, all=len(countries["codes"])))
    return Article("world", "The rest of the world", body, 0.0, [], w.facts)


def acta(number: int, y0: int, y1: int, first: int, seats: Sequence[str], events: Sequence[Mapping],
         abroad: Sequence[Mapping], turns: Sequence[Mapping], series: Mapping, countries: Mapping, planet: Mapping,
         names: Mapping[str, str], blocks: Mapping[str, Mapping], quotes: bool = True) -> dict:
    """One edition of the paper, for the years y0 to y1 of a match that began in `first`.

    Everything comes from the record: `events` (the seats' own and the world's), `abroad` (the record's
    `elsewhere`), `turns`, `series`, `countries`, `world`. `quotes=False` leaves out every word an AI wrote
    (its account of a policy, its statements, its ideas): the public feed shows acts as facts (decision 84).
    """
    events = [e for e in events if y0 <= e["year"] <= y1]
    abroad = [x for x in abroad if y0 <= x["year"] <= y1]
    front = sorted(_front(events, series, first, names), key=lambda a: (-a.value, a.headline))
    government = [_government(c, y0, y1, first, [t for t in turns if t["country"] == c and y0 <= t["year"] <= y1],
                              events, series, names, blocks, quotes) for c in seats]
    government.sort(key=lambda a: (-a.value, a.headline))
    answers = _answers(abroad, names)
    articles = front[:1] + government + front[1:] + answers + [_elsewhere(abroad, countries, planet, y0, y1, first)]
    if not front:
        articles = government + answers + articles[-1:]
    for a in articles:
        assert not a.untraced(), f"numbers without a source in '{a.headline}': {a.untraced()}"
    a, z = y0 - first, y1 - first + 1
    table = [{"country": c, "name": names.get(c, c),
              "rows": [{"what": label, "from": round(series[c][k][a], dec) if dec else int(round(series[c][k][a])),
                        "to": round(series[c][k][z], dec) if dec else int(round(series[c][k][z]))}
                       for k, label, dec in TABLE]} for c in seats]
    return {"paper": PAPER, "number": number, "from": y0, "to": y1, "lead": articles[0].headline,
            "articles": [x.as_dict() for x in articles], "table": table, "quotes": quotes}


def editions(record: Mapping, quotes: bool = True, upto: int | None = None) -> list[dict]:
    """Every edition of a match, from its record: one for each term of four years, to the last year played."""
    first, last = record["first_year"], record["first_year"] + len(record["world"]["pop"]) - 1
    last = last if upto is None else min(last, upto)
    out = []
    for n, y0 in enumerate(range(first, last + 1, TERM), start=1):
        y1 = y0 + TERM - 1
        if y1 > last:
            break
        out.append(acta(n, y0, y1, first, list(record["names"]), record["events"], record["elsewhere"],
                        record["turns"], record["series"], record["countries"], record["world"], record["countries"]["names"],
                        record["blocks"], quotes))
    return out


def markdown(paper: Sequence[Mapping]) -> str:
    """Every edition as one text to read or print."""
    names = {"front": "Front page", "government": "From the government", "abroad": "Answers from abroad",
             "world": "The world"}
    out = [f"# {PAPER}", ""]
    for ed in paper:
        out += [f"## No. {ed['number']}: {ed['from']} to {ed['to']}", ""]
        for a in ed["articles"]:
            out += [f"### {a['headline']}", "", f"*{names.get(a['section'], a['section'])}"
                    + (f" · {a['deck']}" if a.get("deck") else "") + "*", "", *[x for b in a["body"] for x in (b, "")]]
        for t in ed["table"]:
            out += [f"### The term in figures: {t['name']}", "", f"| | {ed['from'] - 1} | {ed['to']} |", "| --- | --- | --- |",
                    *[f"| {r['what']} | {r['from']:,} | {r['to']:,} |" for r in t["rows"]], ""]
    return "\n".join(out)
