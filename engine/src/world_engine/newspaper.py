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


# --- Acta Diurna: the paper of a match, one edition a term (decisions 83, 120, 165, 167, 170) ----------------
# Written by rule from the record, and only by rule: no language model (decisions 83 and 170). Since decision
# 167 it tells the story in a reader's words: what happened and which way things went, with few numbers. The
# figures behind every sentence stay in each article's `facts` and in the edition's `table`.
#
# A paragraph is a small dict: {"text": ...} for the paper's own words, or {"quote": ..., "year": ..., "about":
# ...} for words a government wrote. A government's words are never mixed into the paper's sentences.
PAPER = "Acta Diurna"
VALUE = {"pact_broken": UNSEEN_BITS - 1, "ally_attacked": 8.5, "nuclear_strike": UNSEEN_BITS + 4,
         "interstate_war_start": UNSEEN_BITS, "debt_crisis": 9.2, "interstate_war_end": 8.0, "civil_war_start": 7.3,
         "civil_war_subsides": 6.0, "poverty": 5.0, "prosperity": 5.0, "world_recession": 4.6,
         "democracy_opens": 4.4, "democracy_falls": 4.4, "warming": 4.3}
TABLE = (("gdp", "Income per person, dollars", 0), ("le", "Life expectancy, years", 1),
         ("sat", "Life satisfaction, 0 to 10", 2), ("debt", "Public debt, % of a year's income", 0),
         ("poly", "Electoral democracy, 0 to 1", 2))
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
SHARES = ((10, "a tenth"), (20, "a fifth"), (25, "a quarter"), (33, "a third"), (50, "half"), (67, "two thirds"),
          (75, "three quarters"), (100, "all"))
# What a government did with each policy, in a reader's words: (when the setting rises, when it falls).
# {to} is the country or group the act is aimed at. The words are a draft for the launch session to judge.
MOVES = {
    "income_tax": ("raised income tax", "cut income tax"),
    "consumption_tax": ("raised taxes on what people buy", "cut taxes on what people buy"),
    "corporate_tax": ("raised taxes on companies", "cut taxes on companies"),
    "wealth_tax": ("raised the tax on large fortunes", "lowered the tax on large fortunes"),
    "carbon_price": ("raised the price on carbon", "lowered the price on carbon"),
    "tariffs": ("raised taxes on imports", "lowered taxes on imports"),
    "public_investment": ("put more money into roads, rail and other public works", "cut spending on public works"),
    "research": ("put more money into research", "cut spending on research"),
    "education": ("put more money into schools", "cut spending on schools"),
    "health": ("put more money into health care", "cut spending on health care"),
    "cash_transfers": ("gave more money to the poor", "cut payments to the poor"),
    "basic_income": ("raised the basic income paid to everyone", "lowered the basic income paid to everyone"),
    "pensions": ("raised pensions", "cut pensions"),
    "family_benefits": ("gave more to families with children", "cut benefits for families with children"),
    "family_planning": ("expanded family planning", "cut back family planning"),
    "migration": ("opened the borders further", "closed the borders further"),
    "minimum_wage": ("raised the minimum wage", "lowered the minimum wage"),
    "labour_rules": ("made hiring and firing easier", "tightened the rules that protect workers"),
    "ownership": ("sold state firms to private owners", "took firms into state hands"),
    "clean_energy": ("put more money into clean energy", "cut spending on clean energy"),
    "nuclear_power": ("built up nuclear power", "ran down nuclear power"),
    "fossil_phase_out": ("moved faster to leave coal, oil and gas", "slowed its exit from coal, oil and gas"),
    "elections": ("made elections freer", "made elections less free"),
    "courts": ("made the courts more independent", "brought the courts under its control"),
    "anti_corruption": ("strengthened the agency against corruption", "weakened the agency against corruption"),
    "press": ("tightened its control of the press and the internet", "loosened its control of the press and the internet"),
    "surveillance": ("extended the surveillance of its people", "reduced the surveillance of its people"),
    "repression": ("cracked down on the opposition", "eased its grip on the opposition"),
    "group_exclusion": ("shut {to} out of public life", "let {to} back into public life"),
    "power_sharing": ("shared power with {to}", "shared less power with {to}"),
    "decentralisation": ("handed power to regions and towns", "drew power back to the capital"),
    "justice": ("put more money into police and courts", "cut spending on police and courts"),
    "military": ("put more money into the army", "cut spending on the army"),
    "sanctions": ("imposed sanctions on {to}", "eased its sanctions on {to}"),
    "declare_war": ("declared war on {to}", "withdrew its declaration of war on {to}"),
    "nuclear_strike": ("ordered a nuclear strike on {to}", "called off a nuclear strike on {to}"),
    "ceasefire": ("offered {to} a ceasefire", "withdrew its offer of a ceasefire to {to}"),
    "foreign_aid": ("sent aid to {to}", "cut its aid to {to}"),
}
FIRST_TIME = {"carbon_price": "put a price on carbon", "basic_income": "began to pay everyone a basic income",
              "wealth_tax": "brought in a tax on large fortunes"}                       # from nothing to something
TO_NOTHING = {"sanctions": "lifted its sanctions on {to}", "foreign_aid": "stopped its aid to {to}",
              "carbon_price": "dropped the price on carbon", "repression": "ended its crackdown on the opposition",
              "group_exclusion": "let {to} back into public life"}                       # from something to nothing
BECAUSE = {"repression": "over the way it treats its own people", "war": "over the war it began",
           "nuclear_strike": "over its nuclear strike"}
# How large is a change? A share of the policy's whole range. For the research session to judge.
SLIGHT, SHARP = 0.15, 0.4
# How far must a figure move in a term to be told as a change? For the research session to judge.
RICHER = ((15.0, "people grew much richer"), (6.0, "people grew clearly richer"), (1.0, "people grew a little richer"),
          (-1.0, "incomes hardly moved"), (-5.0, "people grew a little poorer"), (-1e9, "people grew much poorer"))
DEBT_MOVED, MOOD_MOVED, LIFE_LONGER, LIFE_SHORTER, FREER = 5.0, 0.15, 0.8, -0.3, 0.05


def _count(n: int, noun: str | None = None) -> str:
    word = NUMBER_WORDS[n] if 0 <= n < len(NUMBER_WORDS) else str(n)
    return word if noun is None else f"{word} {_plural(n, noun)}"


def _share(percent: float) -> str:
    return min(SHARES, key=lambda x: abs(x[0] - percent))[1]


def _listed(items: Sequence[str], most: int = 6) -> str:
    items = list(dict.fromkeys(items))
    shown, rest = items[:most], len(items) - most
    if rest == 1:
        shown, rest = items, 0
    if rest > 0:
        return ", ".join(shown) + f" and {_count(rest)} more"
    return shown[0] if len(shown) == 1 else ", ".join(shown[:-1]) + " and " + shown[-1]


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def _move(d: Mapping, b: Mapping, names: Mapping[str, str]) -> tuple[str, float]:
    """One change of policy in a reader's words, and how large it is as a share of the policy's range."""
    up, down = MOVES.get(d["block"], (f"stepped up {b['name'].lower()}", f"scaled back {b['name'].lower()}"))
    now, was = d["setting"], d["before"]
    size = abs(now - was) / ((b["max"] - b["min"]) or 1.0)
    if was == 0 and now > 0 and d["block"] in FIRST_TIME:
        phrase = FIRST_TIME[d["block"]]
    elif now == 0 and was > 0 and d["block"] in TO_NOTHING:
        phrase = TO_NOTHING[d["block"]]
    else:
        phrase = up if now > was else down
        small, large = size < SLIGHT, size >= SHARP
        if phrase.startswith(("put more money into", "gave more ")):      # "put much more money into the army"
            phrase = phrase.replace("more", "much more" if large else "a little more" if small else "more", 1)
        elif phrase.startswith(("raised ", "cut ", "lowered ")):           # "sharply raised taxes on imports"
            phrase = ("slightly " if small else "sharply " if large else "") + phrase
    target = d.get("target")
    to = names.get(target, target) if target else ("the rebels" if d["block"] == "ceasefire" else "a part of the population")
    return phrase.format(to=to), size


def _better_off(since: float, base: int) -> str:
    if abs(since) < 3:
        return f"People there are about as well off as in {base}."
    how = "a little" if abs(since) < 15 else "clearly" if abs(since) < 50 else "far"
    return f"People there are {how} {'better' if since > 0 else 'worse'} off than in {base}."


def _debt_words(debt: float) -> str:
    return ("The state owes more than the whole country earns in a year." if debt > 100
            else "The public debt is heavy." if debt >= 70 else "")


def _event(e: Mapping, name: str, names: Mapping[str, str], base: int) -> tuple[str, str] | None:
    """(headline, sentence) for one event, in a reader's words. None: not a story."""
    d, kind = e["data"], e["data"].get("kind")
    n = lambda c: names.get(c, c)  # noqa: E731
    pair = " and ".join(n(x) for x in d.get("between", []))
    if kind == "civil_war_start":
        return f"War in {name}", f"War has broken out in {name}."
    if kind == "civil_war_subsides":
        return f"The fighting in {name} dies down", f"The fighting in {name} has died down. That is fewer deaths, not a peace agreement."
    if kind == "debt_crisis":
        return (f"{name} stops paying its debts",
                f"{name} has stopped paying its debts. About {_share(d.get('written_off', 0) * 100)} of what it owes is "
                f"written off, and nobody will lend to it for {_count(int(d.get('shut_out_years', 0)), 'year')}.")
    if kind == "world_recession":
        return "The world economy shrinks", f"A recession hit the whole world in {e['year']}. No country was spared."
    if kind == "warming":
        return (f"The world is {d.get('line', 0):g} degrees warmer",
                f"The world is now {d.get('line', 0):g} degrees warmer than before industry.")
    if kind == "interstate_war_start":
        return f"War between {pair}", f"{pair} are at war."
    if kind == "interstate_war_end":
        return f"The war between {pair} is over", f"The war between {pair} is over."
    if kind == "nuclear_strike":
        return f"Nuclear strike on {n(d.get('on'))}", f"{n(d.get('by'))} has struck {n(d.get('on'))} with a nuclear weapon."
    if kind in ("democracy_opens", "democracy_falls"):
        dealt = " No government did this: it came from the world." if d.get("dealt") else ""
        if kind == "democracy_opens":
            return f"{name} opens up", f"{name} has opened up: within a year it became far more democratic.{dealt}"
        return f"Democracy breaks down in {name}", f"Democracy has broken down in {name} within a year.{dealt}"
    if kind == "poverty":
        if d.get("measure") == "income":
            return (f"Hard years in {name}", f"People in {name} are poorer than at their best: incomes are down by about "
                                             f"{_share(d.get('below_peak_percent', 0))}.")
        return f"Hard years in {name}", f"Extreme poverty is rising again in {name}."
    if kind == "prosperity":
        if d.get("measure") == "income":
            times = {1.5: "half as much again as", 2.0: "twice what they did", 3.0: "three times what they did",
                     4.0: "four times what they did"}.get(d.get("times"), "far more than")
            return f"Better years in {name}", f"People in {name} now earn {times} in {base}."
        return f"Better years in {name}", f"Extreme poverty in {name} has halved since {base}."
    if kind == "pact_broken":
        other, pact = n(d.get("with")), PACT_NAMES.get(d.get("pact"), "pact")
        return (f"{name} breaks its promise to {other}",
                f"{name} has declared war on {other}, with which it had a {pact}. The promise is broken.")
    if kind == "ally_attacked":
        return (f"An ally of {name} is attacked",
                f"{n(d.get('ally'))}, which {name} had promised to stand by, has been attacked by {n(d.get('by'))}.")
    return None


def _story(section: str, headline: str, body: list, value: float, events: list, facts: dict,
           country: str | None = None, deck: str = "") -> dict:
    return {"section": section, "headline": headline, **({"deck": deck} if deck else {}),
            "body": [x if isinstance(x, dict) else {"text": x} for x in body if x],
            "value": round(value, 2), "events": events, "facts": facts, "country": country}


def _term(c: str, y0: int, y1: int, first: int, series: Mapping) -> tuple[list[str], dict]:
    """How a country fared over a term, in a reader's words, and the figures behind the words."""
    s, a, z = series[c], y0 - first, y1 - first + 1          # the series start the year before the match
    grew = (s["gdp"][z] / s["gdp"][a] - 1) * 100
    debt, mood = s["debt"][z] - s["debt"][a], s["sat"][z] - s["sat"][a]
    life, free = s["le"][z] - s["le"][a], s["poly"][z] - s["poly"][a]
    main = [next(words for limit, words in RICHER if grew >= limit),
            "the public debt grew" if debt > DEBT_MOVED else "the public debt shrank" if debt < -DEBT_MOVED
            else "the public debt stayed about where it was",
            "people were happier with their lives" if mood >= MOOD_MOVED
            else "people were less happy with their lives" if mood <= -MOOD_MOVED
            else "people were about as happy with their lives as before"]
    extra = []
    if life >= LIFE_LONGER:
        extra.append("People can expect to live longer.")
    elif life <= LIFE_SHORTER:
        extra.append("People can expect to live less long.")
    if free >= FREER:
        extra.append("The country became more democratic.")
    elif free <= -FREER:
        extra.append("The country became less democratic.")
    facts = {"income per person, change in %": round(grew, 1), "public debt, change in points": round(debt, 1),
             "life satisfaction, change": round(mood, 2), "life expectancy, change in years": round(life, 2),
             "electoral democracy, change": round(free, 3)}
    return [f"Over these {_count(y1 - y0 + 1, 'year')} {main[0]}, {main[1]} and {main[2]}.", *extra], facts


def _government(c: str, y0: int, y1: int, first: int, turns, every_turn, events, series, names, blocks,
                quotes: bool) -> list[dict]:
    """What one government did in the term: a report, and the smaller stories a reader would want beside it:
    a government that spoke and changed nothing, a government that undid what it had done."""
    name, body, ids, facts = names.get(c, c), [], [], {}
    moves, ideas, watched, silent = [], [], [], []
    for t in turns:
        changed = [d for d in (t.get("receipt") or {}).get("changed", []) if "block" in d and d["block"] in blocks]
        for d in changed:
            phrase, size = _move(d, blocks[d["block"]], names)
            moves.append((size, t["year"], d, phrase))
            facts[f"{t['year']} {d['block']}" + (f" {d['target']}" if d.get("target") else "")] = \
                f"from {d['before']:g} to {d['setting']:g} ({blocks[d['block']]['unit']})"
        for d in (t.get("receipt") or {}).get("changed", []):
            if "idea" in d:
                ideas.append((t["year"], d["idea"]))
            elif "watch" in d:
                watched = d["watch"]
        said = str((t.get("turn") or {}).get("statement") or "").strip()
        if said and not changed and not any("idea" in d for d in (t.get("receipt") or {}).get("changed", [])):
            silent.append(t["year"])
    moves.sort(key=lambda m: (-m[0], m[1], m[2]["block"]))
    statements = [(t["year"], str((t.get("turn") or {}).get("statement") or "").strip()) for t in turns]
    statements = [x for x in statements if x[1]]
    if moves:
        _, year, d, phrase = moves[0]
        head = f"{name} {phrase}"
        deck = f"And {_count(len(moves) - 1, 'other change')} in {_count(y1 - y0 + 1, 'year')}" if len(moves) > 1 else ""
        body.append(f"In {year} the government of {name} {phrase}.")
        if quotes and d.get("measure"):
            body.append({"quote": d["measure"], "year": year, "about": blocks[d["block"]]["name"]})
        by_year: dict[int, list] = {}
        for _, yr, dd, ph in sorted(moves[1:9], key=lambda m: (m[1], -m[0])):
            by_year.setdefault(yr, []).append((dd, ph))
        for yr, items in by_year.items():
            body.append(f"In {yr} it {'also ' if yr == year else ''}{_listed([ph for _, ph in items], most=8)}.")
            body += [{"quote": dd["measure"], "year": yr, "about": blocks[dd["block"]]["name"]}
                     for dd, _ in items if quotes and dd.get("measure")]
        if len(moves) > 9:
            body.append(f"There were {_count(len(moves) - 9, 'smaller change')} besides.")
    else:
        head, deck = f"{name}'s government changes nothing", ""
        body.append(f"The government of {name} changed nothing this term.")
    for year, text in statements[:2] if quotes else []:
        body.append({"quote": text, "year": year, "about": "to the public"})
    for year, text in ideas:
        body.append(f"In {year} it tried an idea of its own, one that is on no list.")
        if quotes:
            body.append({"quote": text, "year": year, "about": "its own idea"})
    for e in events:
        d = e["data"]
        if e.get("country") != c or e["type"] != "policy_change":
            continue
        if d.get("by_rule") and d.get("block") in blocks:
            body.append(f"In {e['year']} a rule the government had written acted by itself: it "
                        f"{_move(d, blocks[d['block']], names)[0]}.")
            ids.append(e["id"])
        elif "pact" in d and d.get("act") in ("agreed", "left") and e.get("line"):
            body.append(f"In {e['year']} {e['line']}.")
            ids.append(e["id"])
    if watched:
        body.append(f"It asked its officials for reports on {_listed([names.get(x, x) for x in watched])}.")
    back = sum(len((t.get("receipt") or {}).get("refused", [])) for t in turns)
    if back:
        body.append(f"Its officials sent back {_count(back, 'instruction')} they could not carry out.")
        facts["instructions sent back"] = back
    out = [_story("government", head, body, sum(m[0] for m in moves), ids, facts, c, deck)]

    # what the people of the country lived through, told from its figures: nobody was asked
    words, figures = _term(c, y0, y1, first, series)
    s, k = series[c], y1 - first + 1
    low = max(s["sat"][:k + 1]) - s["sat"][k]
    if low >= 0.5:
        words.append(f"People are less content than at any time since {first - 1}.")
        figures["life satisfaction, below its highest since the start"] = round(low, 2)
    since = (s["gdp"][k] / s["gdp"][0] - 1) * 100
    words.append(_better_off(since, first - 1))
    figures[f"income per person, change in % since {first - 1}"] = round(since, 1)
    mood = "better" if "happier" in words[0] else "harder" if "less happy" in words[0] else "much the same"
    out.append(_story("people", f"Life in {name}: {mood}", words, 2.0, [], figures, c,
                      "Told from the country's figures. Nobody was asked."))

    # the smaller stories: read from the record, never from what a government wrote
    if silent:
        years = _listed([str(y) for y in silent])
        out.append(_story("notebook", f"{name}'s government speaks and changes nothing",
                          [f"In {years} the government of {name} addressed the public and changed no policy."]
                          + ([{"quote": dict(statements)[silent[0]], "year": silent[0], "about": "to the public"}] if quotes else []),
                          3.0, [], {"years with a statement and no change": silent}, c))
    for _, year, d, phrase in moves:      # a change that undoes the government's own earlier change of the same policy
        earlier = [(t["year"], x) for t in every_turn if t["country"] == c and t["year"] < year
                   for x in (t.get("receipt") or {}).get("changed", [])
                   if x.get("block") == d["block"] and x.get("target") == d.get("target")]
        if earlier:
            when, last = earlier[-1]
            if (last["setting"] - last["before"]) * (d["setting"] - d["before"]) < 0 and year - when <= 8:
                was = _move(last, blocks[d["block"]], names)[0]
                out.append(_story("notebook", f"{name} turns around",
                                  [f"In {when} the government of {name} {was}. In {year} it {phrase}."], 3.5, [],
                                  {"policy": d["block"], "first": f"{when}: {last['before']:g} to {last['setting']:g}",
                                   "then": f"{year}: {d['before']:g} to {d['setting']:g}"}, c))
                break
    return out


def _front(events, series, first: int, names) -> list[dict]:
    """The events of the term. Several events of one kind in one country are one story."""
    stories: dict[tuple, dict] = {}
    for e in events:
        kind, c = e["data"].get("kind"), e.get("country")
        if e["type"] not in ("conflict", "shock", "threshold", "treaty") or kind not in VALUE:
            continue
        told = _event(e, names.get(c, c), names, first - 1)
        if not told:
            continue
        s = stories.setdefault((told[0], c), {"lines": [], "ids": [], "value": 0.0, "year": e["year"], "facts": {}, "said": {}})
        again = (kind, e["data"].get("measure"))          # a deeper fall or a further rise replaces the earlier line
        if again in s["said"]:
            s["lines"][s["said"][again]] = told[1]
        elif told[1] not in s["lines"]:
            s["said"][again] = len(s["lines"])
            s["lines"].append(told[1])
        s["ids"].append(e["id"])
        s["value"] = max(s["value"], VALUE[kind]) + 0.1 * (len(s["ids"]) - 1)
        s["year"] = e["year"]
        s["facts"][f"{e['year']} {kind}"] = e.get("line") or kind
    out = []
    for (head, c), s in stories.items():
        body = list(s["lines"])
        if c in series:
            v, k = series[c], s["year"] - first + 1
            since = (v["gdp"][k] / v["gdp"][0] - 1) * 100
            body += [_better_off(since, first - 1), _debt_words(v["debt"][k])]
            s["facts"].update({f"income per person, change in % since {first - 1}": round(since, 1),
                               "public debt, % of a year's income": round(v["debt"][k], 1)})
        out.append(_story("front", head, body, s["value"], s["ids"], s["facts"], c))
    return out


def _answers(abroad, names) -> list[dict]:
    """What countries nobody governs did in answer to a government in the match, told together."""
    groups: dict[tuple, list] = {}
    for x in abroad:
        if x.get("answers"):
            groups.setdefault((x["answers"], x["because"], x["year"]), []).append(x)
    out = []
    for (g, why, year), xs in sorted(groups.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])):
        who, gname = _listed([names.get(x["country"], x["country"]) for x in xs]), names.get(g, g)
        n = len({x["country"] for x in xs})
        facts = {f"{year} {x['country']}": f"{why}: setting {x.get('setting')}" for x in xs}
        if why == "arming":
            head = f"{gname}'s neighbours arm in answer"
            body = [f"After {gname} built up its army, {who} put more money into {'their own armies' if n > 1 else 'its own army'} in {year}."]
        elif why == "disarming":
            head = f"{gname}'s neighbours cut back their armies again"
            body = [f"As {gname} cut back its army, {who} did the same in {year}."]
        elif why == "calm":
            head = f"Sanctions on {gname} lifted"
            body = [f"In {year} {who} lifted {'their' if n > 1 else 'its'} sanctions on {gname}: what they had answered is over."]
        else:
            head = f"{_cap(_count(n, 'country'))} cut trade with {gname}" if n > 1 else f"{who} cuts trade with {gname}"
            body = [f"In {year} {who} imposed sanctions on {gname} {BECAUSE.get(why, 'over what it did')}."]
        out.append(_story("abroad", head, body, 6.0 + n / 10.0, [], facts, g))
    return out


def _contacts(events, seats, names) -> list[dict]:
    """Governments that wrote to each other or made an offer in private. The paper says that they were in
    contact and not what passed between them, as with a meeting behind closed doors (decision 175)."""
    met: dict[tuple, int] = {}
    for e in events:
        d = e["data"]
        other = d.get("to") if "message" in d else d.get("with") if d.get("act") in ("offered", "withdrawn") else None
        if e["type"] == "policy_change" and other:
            met.setdefault(tuple(sorted((e["country"], other))), e["year"])
    return [_story("abroad", f"{names.get(a, a)} and {names.get(b, b)} in private contact",
                   [f"The governments of {names.get(a, a)} and {names.get(b, b)} were in contact in {year}. "
                    "What passed between them is not public."], 4.0, [], {"year": year}, None)
            for (a, b), year in sorted(met.items(), key=lambda kv: (kv[1], kv[0]))]


def _elsewhere(abroad, countries, planet, y0: int, y1: int, first: int) -> dict:
    names, body, counted = countries["names"], [], {}
    who = lambda kind: [names.get(x["country"], x["country"]) for x in abroad if x.get("kind") == kind]  # noqa: E731
    for kind, say in (("civil_war_start", "War broke out in {who}."), ("civil_war_subsides", "Fighting died down in {who}."),
                      ("interstate_war_start", "War between countries began: {who}."),
                      ("democracy_opens", "{who} opened up and became more democratic."),
                      ("democracy_falls", "Democracy broke down in {who}.")):
        if who(kind):
            body.append(say.format(who=_listed(who(kind))))
            counted[kind] = len(set(who(kind)))
            counted[kind + ", not named"] = max(len(set(who(kind))) - 6, 0)
    broke = who("debt_crisis")
    if broke:
        n = len(set(broke))
        body.append(f"{_cap(_count(n, 'country'))} stopped paying {'their' if n > 1 else 'its'} debts: {_listed(broke)}.")
        counted["debt_crisis"], counted["debt_crisis, not named"] = n, max(n - 6, 0)
    k = y1 - first + 1
    at_war = sum(1 for v in countries["war"][k] if v)
    pop, warm = planet["pop"][k - 1], planet["warming"][k - 1]
    body.append(f"At the end of {y1} the world had {pop:.1f} billion people and was {warm:.1f} degrees warmer than "
                f"before industry. {_cap(_count(at_war, 'country'))} {'was' if at_war == 1 else 'were'} at war.")
    facts = {"people in the world, billions": round(pop, 1), "warming in degrees": round(warm, 1),
             "countries at war": at_war, "of countries": len(countries["codes"]), **counted}
    return _story("world", "The rest of the world", body, 0.0, [], facts)


def untraced(article: Mapping, first: int = 1900, last: int = 2200) -> list[str]:
    """Numbers in an article's own words that are neither a year nor among its facts. A government's quoted
    words are its own and are not checked: the paper does not vouch for them."""
    text = " ".join([article["headline"], article.get("deck", ""), *[b["text"] for b in article["body"] if "text" in b]])
    known = set(_NUMBER.findall(" ".join(str(v) for v in article["facts"].values()) + " " + " ".join(article["facts"])))
    return sorted(n for n in set(_NUMBER.findall(text))
                  if n not in known and not (n.isdigit() and first <= int(n) <= last))


def acta(number: int, y0: int, y1: int, first: int, seats: Sequence[str], events: Sequence[Mapping],
         abroad: Sequence[Mapping], turns: Sequence[Mapping], series: Mapping, countries: Mapping, planet: Mapping,
         names: Mapping[str, str], blocks: Mapping[str, Mapping], quotes: bool = True) -> dict:
    """One edition of the paper, for the years y0 to y1 of a match that began in `first`.

    Everything comes from the record: `events` (the seats' own and the world's), `abroad` (the record's
    `elsewhere`), `turns`, `series`, `countries`, `world`. `quotes=False` leaves out every word an AI wrote
    (its account of a policy, its statements, its ideas): the public feed shows acts as facts (decision 84).
    """
    term = [e for e in events if y0 <= e["year"] <= y1]
    near = [x for x in abroad if y0 <= x["year"] <= y1]
    front = sorted(_front(term, series, first, names), key=lambda a: (-a["value"], a["headline"]))
    reports = [_government(c, y0, y1, first, [t for t in turns if t["country"] == c and y0 <= t["year"] <= y1],
                           turns, term, series, names, blocks, quotes) for c in seats]
    reports.sort(key=lambda r: (-r[0]["value"], r[0]["headline"]))
    government = [a for r in reports for a in r]
    rest = _answers(near, names) + _contacts(term, seats, names) + [_elsewhere(near, countries, planet, y0, y1, first)]
    articles = (front[:1] + government + front[1:] + rest) if front else (government + rest)
    for a in articles:
        assert not untraced(a), f"numbers without a source in '{a['headline']}': {untraced(a)}"
    a, z = y0 - first, y1 - first + 1
    table = [{"country": c, "name": names.get(c, c),
              "rows": [{"what": label, "from": round(series[c][k][a], dec) if dec else int(round(series[c][k][a])),
                        "to": round(series[c][k][z], dec) if dec else int(round(series[c][k][z]))}
                       for k, label, dec in TABLE]} for c in seats]
    return {"paper": PAPER, "number": number, "from": y0, "to": y1, "lead": articles[0]["headline"],
            "articles": articles, "table": table, "quotes": quotes}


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
                        record["turns"], record["series"], record["countries"], record["world"],
                        record["countries"]["names"], record["blocks"], quotes))
    return out


SECTIONS = {"front": "Front page", "government": "From the government", "people": "The country", "notebook": "Notebook",
            "abroad": "Abroad", "world": "The world"}


def markdown(paper: Sequence[Mapping]) -> str:
    """Every edition as one text to read or print."""
    out = [f"# {PAPER}", ""]
    for ed in paper:
        out += [f"## No. {ed['number']}: {ed['from']} to {ed['to']}", ""]
        for a in ed["articles"]:
            out += [f"### {a['headline']}", "", f"*{SECTIONS.get(a['section'], a['section'])}"
                    + (f" · {a['deck']}" if a.get("deck") else "") + "*", ""]
            for b in a["body"]:
                out += ([b["text"], ""] if "text" in b else
                        [f"> \"{b['quote']}\"", ">", f"> The government's own words, {b['year']}"
                         + (f", on {b['about'].lower()}" if b.get("about") and b["about"] not in ("to the public",) else "")
                         + ".", ""])
        for t in ed["table"]:
            out += [f"### The term in figures: {t['name']}", "", f"| | {ed['from'] - 1} | {ed['to']} |", "| --- | --- | --- |",
                    *[f"| {r['what']} | {r['from']:,} | {r['to']:,} |" for r in t["rows"]], ""]
    return "\n".join(out)
