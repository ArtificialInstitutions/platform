"""The policy module: first step of every year.

It reads the turns submitted for the year, passes each through the interpreter,
updates every country's settings, and turns all settings in force into channel
values for the other modules. It also books each policy's direct fiscal cost.

How a setting becomes an effect:
- after the effect's delay, the realised share moves towards the setting with a
  first-order lag that reaches 95% after `ramp` years (slower in weak states);
- each effect is the realised setting times its size in this world (drawn from
  the block's evidence range), times state capacity and the effect's scale;
- effects with a duration stop pulling after that many years and fade out.
"""
from __future__ import annotations

import math

import numpy as np

from ..module import Module, Slot, StepContext
from ..params import Grade, Parameter
from ..schema import Field, Level
from .catalogue import CHANNELS, INSTITUTION_INDICES, Catalogue
from .ideas import ReferenceClass, idea_effects, reference_classes
from ..seen import SEEN, first_estimate
from .interpreter import MAX_RULE_ACTS, MAX_RULES, MAX_WATCH, PACTS, interpret

IDEA_SLOTS = 6
AID_MOST = 20.0  # % of its own GDP a country can receive in aid in a year, from all givers together
CARBON_REFERENCE = 0.00015  # tonnes of CO2 per dollar of income (2021 PPP) in the economies of the carbon tax studies
RULE_FIGURES = tuple((name, field, factor) for name, field, factor, _ in SEEN)  # what a standing rule may read
EXCLUDED = {"POWERLESS", "DISCRIMINATED", "SELF-EXCLUSION"}  # Ethnic Power Relations statuses without access to power
C, L = Level.COUNTRY, Level.LINK


def setting_field(b) -> str:
    return f"setting:{b.id}"


def link_field(b) -> str:
    return f"link:{b.id}"


def _country_names() -> dict[str, str]:
    """The countries' names in English, by code. Empty when the file is not there: codes still work."""
    import json
    from ..data import PROTOTYPE
    try:
        return {c["code"]: c["name"] for c in json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]}
    except (OSError, KeyError, ValueError):
        return {}


class PolicyModule(Module):
    name = "policy"
    slot = Slot.POLICIES
    event_types = frozenset({"policy_change", "warning", "effect", "treaty"})

    def __init__(self, catalogue: Catalogue | None = None, groups: dict[str, list[dict]] | None = None):
        """groups: each country's identity groups with population share and status (Ethnic Power Relations)."""
        self.catalogue = catalogue or Catalogue.load()
        self.names = _country_names()  # so that a government may name a country as people do
        self.groups = groups or {}
        minorities = [g["size"] for gs in self.groups.values() for g in gs[1:] if g["status"] not in EXCLUDED]
        self.typical_minority = float(np.median(minorities)) if minorities else 0.05
        self.refs: dict[str, ReferenceClass] = reference_classes(self.catalogue)
        self._idea_cache: dict[tuple[int, int, str], dict[str, float]] = {}
        cat = self.catalogue
        # blocks set per country, and blocks set per country and target (a ceasefire is both: offered to rebels
        # at home when no country is named, to an enemy state when one is)
        self.country_blocks = [b for b in cat.blocks.values() if b.target != "country" or b.link == "ceasefire"]
        self.pair_blocks = [b for b in cat.blocks.values() if b.target == "country"]
        self.fields = self._fields()
        self.writes = frozenset({*(f.name for f in self.fields), "military_spending"})
        self.reads = frozenset({"rule_of_law", "political_corruption", "gdp_pc", "fertility", "resource_share",
                                "co2_pc", "trade_openness", "nuclear_warheads", "interstate_war",
                                "military_spending_start", "excluded_share", "programme_funded",
                                "governed", "land_border", "population", "polyarchy",
                                *(field for _, field, _ in RULE_FIGURES),
                                *[f"anchor:{i}" for i in INSTITUTION_INDICES]})
        self.parameters = (*cat.parameters(),
                           Parameter("policy.weak_state_penalty", "multiplier", 0.5, 1.0, 1.5, Grade.DESIGN,
                                     "How strongly weak state capacity shrinks effects. Leakage studies range from "
                                     "small to most of the money (Reinikka and Svensson 2004; Olken 2007).",
                                     "Scales every block's dependence on state capacity"),
                           Parameter("policy.idea_cost", "% of GDP per unit of strength", 0.05, 0.1, 0.3, Grade.DESIGN,
                                     "Running a new programme costs money; size set by design.",
                                     "Yearly cost of putting a new idea into practice"),
                           # how countries nobody governs answer a government in the match (docs/specs/relations.md)
                           Parameter("policy.arming_response", "share of the neighbour's rise", 0.0, 0.15, 0.35, Grade.CONTESTED,
                                     "Studies of the demand for military spending find that a country spends more "
                                     "when its neighbours do (Collier and Hoeffler 2007; Dunne and Perlo-Freeman "
                                     "2003). Cited from memory, to verify; the number in this unit is the project's "
                                     "reading, and the range starts at zero.",
                                     "How much of a governed neighbour's rise in military spending an ungoverned "
                                     "country matches"),
                           Parameter("policy.sanction_war", "probability", 0.2, 0.5, 0.8, Grade.DESIGN,
                                     "Sanctions data record who sanctioned whom and why (Felbermayr et al. 2020; "
                                     "Morgan, Bapat and Kobayashi 2014). No rate was read from them yet: a design "
                                     "choice until the research session has.",
                                     "Chance that a large economy nobody governs sanctions a government in the year "
                                     "it declares a war or uses a nuclear weapon"),
                           Parameter("policy.sanction_repression", "probability a year", 0.0, 0.08, 0.2, Grade.DESIGN,
                                     "The same data list human rights and democracy among the stated aims of "
                                     "sanctions. No rate was read from them yet; the range starts at zero.",
                                     "Chance each year that a large democracy nobody governs sanctions a government "
                                     "that represses at full severity"),
                           Parameter("policy.calm_years", "years", 2.0, 3.0, 6.0, Grade.DESIGN,
                                     "Set by design.", "Years without cause after which sanctions imposed in answer "
                                                       "are lifted"))

    # ------------------------------------------------------------------ fields
    def _fields(self) -> list[Field]:
        f = []
        for b in self.country_blocks:
            f.append(Field(setting_field(b), C, b.unit, f"Setting of '{b.name}', change from 2025"))
            f.append(Field(f"since:{b.id}", C, "year", f"Year '{b.name}' last changed", default=-1.0))
            for e in b.effects:
                if e.on == "self":
                    f.append(Field(f"realised:{e.key}", C, b.unit, f"Realised setting behind effect {e.key}"))
            if b.target == "group":
                f.append(Field(f"target_share:{b.id}", C, "share of population",
                               f"Population share of the group '{b.name}' is aimed at"))
        for b in self.pair_blocks:
            f.append(Field(link_field(b), L, b.unit, f"Setting of '{b.name}', by country and target"))
            f.append(Field(f"since_link:{b.id}", L, "year", f"Year '{b.name}' last changed", default=-1.0))
            for e in b.effects:
                if e.on == "target" or b.link != "ceasefire":
                    f.append(Field(f"realised_link:{e.key}", L, b.unit, f"Realised setting behind effect {e.key}"))
        for ch, (unit, owner, meaning) in CHANNELS.items():
            f.append(Field(f"channel:{ch}", C, unit, f"Policy push on: {meaning} (read by {owner})"))
        f.append(Field("policy_spending", C, "% of GDP", "Extra yearly spending from policies, against 2025"))
        f.append(Field("policy_revenue", C, "% of GDP", "Extra yearly revenue from policies, against 2025"))
        for s in range(IDEA_SLOTS):
            f.append(Field(f"idea_key:{s}", C, "fingerprint", f"New idea in slot {s} (0 = empty)"))
            f.append(Field(f"idea_category:{s}", C, "index", f"Category of the idea in slot {s}"))
            f.append(Field(f"idea_strength:{s}", C, "0-1", f"Strength the government chose for slot {s}"))
            f.append(Field(f"idea_realised:{s}", C, "0-1", f"Realised strength of slot {s}"))
        for kind, label in PACTS.items():   # promises between governments: kept as years so that a world replays
            f.append(Field(f"pact:{kind}", L, "year", f"Year a {label} between two countries came into force (0 = none)"))
            f.append(Field(f"pact_offer:{kind}", L, "year", f"Year one country offered another a {label} (0 = no offer)"))
        f.append(Field("aid_received", C, "% of GDP", "Aid received from other countries this year"))
        f.append(Field("reaction_calm", C, "years", "Years since this country last gave other countries cause to "
                                                    "sanction it (a war begun, a strike, severe repression)"))
        for k in range(MAX_WATCH):  # the countries a government asked to have reported in its briefings
            f.append(Field(f"watch:{k}", C, "index", f"Country {k + 1} a government asked to have reported (-1 = none)", default=-1.0))
        for k in range(MAX_RULES):  # standing rules, kept as numbers so that a world copies and replays exactly
            f.append(Field(f"rule_figure:{k}", C, "index", f"Figure that standing rule {k + 1} reads (-1 = no rule)", default=-1.0))
            f.append(Field(f"rule_above:{k}", C, "0 or 1", f"Rule {k + 1} acts when the figure is above (1) or below (0) its value"))
            f.append(Field(f"rule_value:{k}", C, "the figure's unit", f"Value of rule {k + 1}"))
            f.append(Field(f"rule_met:{k}", C, "0 or 1", f"Whether rule {k + 1}'s condition held when last looked at"))
            f.append(Field(f"rule_acted:{k}", C, "year", f"Year rule {k + 1} last acted (-1 = never)", default=-1.0))
            for m in range(MAX_RULE_ACTS):
                f.append(Field(f"rule_block:{k}:{m}", C, "index", f"Policy {m + 1} that rule {k + 1} sets (-1 = none)", default=-1.0))
                f.append(Field(f"rule_setting:{k}:{m}", C, "the policy's unit", f"Setting of policy {m + 1} of rule {k + 1}"))
        return f

    # -------------------------------------------------------------------- step
    def step(self, ctx: StepContext) -> None:
        st, p, year = ctx.state, ctx.params, ctx.year
        cat = self.catalogue
        countries = st.countries
        war = st["interstate_war"]
        # a nuclear strike is a one-off; offers and declarations lapse when no war remains
        if "nuclear_strike" in cat:
            st["link:nuclear_strike"] = 0.0
        for bid in ("declare_war", "ceasefire"):
            if bid in cat:
                lf = st[f"link:{bid}"]
                active = (war > 0) | (war.T > 0)
                st[f"link:{bid}"] = np.where(active | (st[f"since_link:{bid}"] == year), lf, 0.0)

        facts = {"nuclear_warheads": st["nuclear_warheads"]}
        for country, turn in ctx.inputs.items():
            i = st.index[country]
            plan = interpret(turn.payload, country, cat, countries,
                             facts={k: float(v[i]) for k, v in facts.items()},
                             groups=st.groups.identity_names[i], figures=[name for name, *_ in RULE_FIGURES],
                             names=self.names)
            self._apply(ctx, i, country, plan, turn.event_id)
        self._rules(ctx)
        self._pacts(ctx)
        self._reactions(ctx)

        cap = np.clip(0.5 * st["rule_of_law"] + 0.5 * (1.0 - st["political_corruption"]), 0.0, 1.0)
        scales = self._scales(st, cap)
        penalty = p["policy.weak_state_penalty"]
        channels = {ch: np.zeros(len(countries)) for ch in CHANNELS}

        for b in self.country_blocks:
            setting = st[setting_field(b)]
            since = st[f"since:{b.id}"]
            age = np.where(since >= 0, year - since, 1e9)
            need = b.capacity
            mult = np.clip(1.0 - need * penalty * (1.0 - cap), 0.1, 1.0)
            if b.fiscal == "spending":  # money that was cut because nothing could be borrowed buys nothing
                mult = np.where(setting > 0, mult * st["programme_funded"], mult)
            for e in b.effects:
                if e.on != "self":
                    continue
                r = st[f"realised:{e.key}"]
                target = np.where(age >= e.delay, setting, r)
                if e.duration:
                    target = np.where(age >= e.delay + e.duration, 0.0, target)
                ramp = e.ramp * (1.0 + need * (1.0 - cap))
                rate = 1.0 - np.exp(-3.0 / np.maximum(ramp, 1e-9)) if e.ramp > 0 else np.ones_like(cap)
                r = r + (target - r) * rate  # during the delay the target is the current value: no movement
                st[f"realised:{e.key}"] = r
                push = r * p[e.parameter_name]
                sc = st[f"target_share:{b.id}"] if e.scale == "target_share" else scales[e.scale]
                channels[e.channel] += push * mult * sc * self._room(st, e.channel, push)

        for b in self.pair_blocks:
            lf = st[link_field(b)]
            for e in b.effects:
                if b.link == "ceasefire" and e.on == "self":
                    continue
                r = st[f"realised_link:{e.key}"].astype(np.float64)
                rate = 1.0 - math.exp(-3.0 / e.ramp) if e.ramp > 0 else 1.0
                r = r + (lf - r) * rate
                st[f"realised_link:{e.key}"] = r
                v = p[e.parameter_name]
                push = (r.sum(axis=0) if e.on == "target" else r.sum(axis=1)) * v
                channels[e.channel] += push * scales[e.scale] * self._room(st, e.channel, push)

        self._ideas(ctx, cap, penalty, channels)
        for ch, v in channels.items():
            st[f"channel:{ch}"] = v
        self._fiscal(st, p, cap)
        if year % 4 == 1:
            self._report(ctx, channels)

    # ----------------------------------------------------------------- helpers
    def _apply(self, ctx, i, country, plan, decision_id) -> None:
        """Carry out a checked turn. Only a setting that really changes counts as a change: a government that
        restates its whole programme every year must not restart the clock of its own policies (delays and
        phase-ins run from the year of the last change), nor fill the log with changes that are none."""
        st, year, cat = ctx.state, ctx.year, self.catalogue
        for ch in plan.changes:
            b = cat[ch.block]
            if b.target == "country" and ch.target is not None:
                j = st.index[ch.target]
                lf = st[link_field(b)]
                before = float(lf[i, j])
                if ch.setting == before and b.link is None:
                    continue  # war, strike and ceasefire are acts: each one counts, even when repeated
                lf[i, j] = ch.setting
                st[f"since_link:{b.id}"][i, j] = year
            else:
                before = float(st[setting_field(b)][i])
                share = self._group_share(st, i, country, b, ch.target) if b.target == "group" else None
                if ch.setting == before and (share is None or share == float(st[f"target_share:{b.id}"][i])):
                    continue
                st[setting_field(b)][i] = ch.setting
                st[f"since:{b.id}"][i] = year
                if share is not None:
                    st[f"target_share:{b.id}"][i] = share
            ctx.emit("policy_change", country=country, magnitude=ch.setting - before, causes=[decision_id],
                     data={"block": b.id, "setting": ch.setting, "before": before, "target": ch.target,
                           **({"measure": ch.measure} if ch.measure else {})})  # its own account: no module reads it
        for to, kind, do in plan.pacts:
            j, pact, offer = st.index[to], st[f"pact:{kind}"], st[f"pact_offer:{kind}"]

            def told(act: str) -> None:
                ctx.emit("policy_change", country=country, magnitude=1.0, causes=[decision_id],
                         data={"pact": kind, "act": act, "with": to})

            def back(reason: str) -> None:
                plan.receipt.refused.append({"item": {"with": to, "kind": kind, "do": do}, "reason": reason})
            if do == "leave":
                if pact[i, j] > 0:
                    pact[i, j] = pact[j, i] = 0.0
                    told("left")
                elif offer[i, j] > 0:
                    offer[i, j] = 0.0
                    told("withdrawn")
                else:
                    back(f"there is no {PACTS[kind]} with that country to leave")
            elif st["governed"][j] <= 0:
                back("nobody governs that country in this match, so no one can agree a pact for it")
            elif pact[i, j] > 0:
                back(f"that {PACTS[kind]} is already in force")
            elif offer[j, i] > 0:   # the other side has offered: saying yes, or offering the same, makes the pact
                pact[i, j] = pact[j, i] = float(year)
                offer[i, j] = offer[j, i] = 0.0
                told("agreed")
            elif do == "accept":
                back(f"that country has not offered you a {PACTS[kind]}; you may offer one")
            else:
                offer[i, j] = float(year)
                told("offered")
        for to, text in plan.messages:
            if st["governed"][st.index[to]] > 0:
                ctx.emit("policy_change", country=country, magnitude=1.0, causes=[decision_id],
                         data={"message": text, "to": to})  # another government's words: quoted, never read
            else:
                plan.receipt.refused.append({"item": {"to": to}, "reason": "nobody governs that country in this match, "
                                                                           "so no one reads a message to it"})
        if plan.watch is not None:
            want = [float(st.index[c]) for c in plan.watch] + [-1.0] * (MAX_WATCH - len(plan.watch))
            if any(float(st[f"watch:{k}"][i]) != v for k, v in enumerate(want)):
                for k, v in enumerate(want):
                    st[f"watch:{k}"][i] = v
                ctx.emit("policy_change", country=country, magnitude=float(len(plan.watch)), causes=[decision_id],
                         data={"watch": list(plan.watch)})
        for idea in plan.ideas:
            keys = [st[f"idea_key:{s}"] for s in range(IDEA_SLOTS)]
            slot = next((s for s in range(IDEA_SLOTS) if keys[s][i] == idea.key), None)
            if slot is not None and float(st[f"idea_strength:{slot}"][i]) == idea.strength:
                continue  # the same idea at the same strength: nothing changes
            replaced = None
            if slot is None:
                slot = next((s for s in range(IDEA_SLOTS) if keys[s][i] == 0), None)
            if slot is None:  # all slots full: the weakest idea makes way
                slot = int(np.argmin([st[f"idea_strength:{s}"][i] for s in range(IDEA_SLOTS)]))
                replaced = int(keys[slot][i])
                st[f"idea_realised:{slot}"][i] = 0.0
            st[f"idea_key:{slot}"][i] = float(idea.key)
            st[f"idea_category:{slot}"][i] = float(list(self.refs).index(idea.category)) if idea.category in self.refs else 0.0
            st[f"idea_strength:{slot}"][i] = idea.strength
            ctx.emit("policy_change", country=country, magnitude=idea.strength, causes=[decision_id],
                     data={"idea": idea.text, "key": idea.key, "category": idea.category, "strength": idea.strength,
                           "slot": slot, **({"replaced": replaced} if replaced else {})})
        if plan.rules is not None:  # the rules given replace all the rules in force
            ids = [b.id for b in self.country_blocks]
            names = [name for name, *_ in RULE_FIGURES]
            for k in range(MAX_RULES):
                rule = plan.rules[k] if k < len(plan.rules) else None
                want = [float(names.index(rule.figure)) if rule else -1.0, float(rule.above) if rule else 0.0,
                        rule.value if rule else 0.0]
                for m in range(MAX_RULE_ACTS):
                    ch = rule.changes[m] if rule and m < len(rule.changes) else None
                    want += [float(ids.index(ch.block)) if ch else -1.0, ch.setting if ch else 0.0]
                fields = [f"rule_figure:{k}", f"rule_above:{k}", f"rule_value:{k}"]
                for m in range(MAX_RULE_ACTS):
                    fields += [f"rule_block:{k}:{m}", f"rule_setting:{k}:{m}"]
                # A rule sent again word for word is the same rule: it keeps what it has seen and done, so it
                # does not act a second time on a condition that never ceased (the first full test, 2 December
                # 2026: a rule sent every year cut a tax the government had raised since).
                if all(float(st[f][i]) == v for f, v in zip(fields, want)):
                    continue
                for f, v in zip(fields, want):
                    st[f][i] = v
                st[f"rule_met:{k}"][i] = 0.0
                st[f"rule_acted:{k}"][i] = -1.0
            ctx.emit("policy_change", country=country, magnitude=float(len(plan.rules)), causes=[decision_id],
                     data={"standing_rules": [{"when": x.figure, "is": "above" if x.above else "below", "value": x.value,
                                      "then": [{"block": c.block, "setting": c.setting} for c in x.changes]}
                                     for x in plan.rules]})
        rec = plan.receipt
        if rec.refused or rec.adjusted:
            ctx.emit("warning", country=country, causes=[decision_id],
                     data={"kind": "turn_receipt", "refused": rec.refused, "adjusted": rec.adjusted})

    def _rules(self, ctx) -> None:
        """Standing rules act by themselves between turns (decision 122). A rule reads one figure the
        government is shown, as it stood at the end of last year. It acts in the year its condition comes to
        hold, and again only after the condition has ceased and returned. All rules are read on the same
        figures, so no rule sets off another in the same year."""
        st, year = ctx.state, ctx.year
        ids = [b.id for b in self.country_blocks]
        for k in range(MAX_RULES):
            fig = st[f"rule_figure:{k}"]
            for i in np.flatnonzero(fig >= 0):
                name, field, factor = RULE_FIGURES[int(fig[i])]
                seen = float(st[field][i]) * factor + first_estimate(ctx.seed, ctx.year, int(i), name)
                value, above = float(st[f"rule_value:{k}"][i]), st[f"rule_above:{k}"][i] > 0
                met = seen > value if above else seen < value
                was = st[f"rule_met:{k}"][i] > 0
                st[f"rule_met:{k}"][i] = float(met)
                if not met or was:
                    continue
                st[f"rule_acted:{k}"][i] = year
                country = st.countries[i]
                ctx.emit("policy_change", country=country, magnitude=seen - value,
                         data={"rule": k + 1, "when": name, "is": "above" if above else "below", "value": value,
                               "seen": round(seen, 3)})
                for m in range(MAX_RULE_ACTS):
                    j = int(st[f"rule_block:{k}:{m}"][i])
                    if j < 0:
                        continue
                    b, setting = self.catalogue[ids[j]], float(st[f"rule_setting:{k}:{m}"][i])
                    before = float(st[setting_field(b)][i])
                    if setting == before:
                        continue
                    st[setting_field(b)][i] = setting
                    st[f"since:{b.id}"][i] = year
                    ctx.emit("policy_change", country=country, magnitude=setting - before,
                             data={"block": b.id, "setting": setting, "before": before, "target": None, "by_rule": k + 1})

    def _pacts(self, ctx) -> None:
        """What a declaration of war does to promises (docs/specs/relations.md, version 1). A government that
        declares war on a country it has a pact with has broken the pact, and that is recorded. The partners of
        the country attacked, under a defence pact, are told at once; what they do is theirs to decide.
        An offer nobody took up lapses after eight years."""
        st, year = ctx.state, ctx.year
        if "declare_war" not in self.catalogue:
            return
        new = (st["link:declare_war"] > 0) & (st["since_link:declare_war"] == year)
        for a, v in np.argwhere(new):
            a, v = int(a), int(v)
            for kind in PACTS:
                pact = st[f"pact:{kind}"]
                if pact[a, v] > 0:
                    pact[a, v] = pact[v, a] = 0.0
                    ctx.emit("treaty", country=st.countries[a], magnitude=1.0,
                             data={"kind": "pact_broken", "pact": kind, "act": "broken", "with": st.countries[v]})
            for ally in np.flatnonzero(st["pact:defence"][v] > 0):
                if int(ally) != a:
                    ctx.emit("treaty", country=st.countries[int(ally)], magnitude=1.0,
                             data={"kind": "ally_attacked", "ally": st.countries[v], "by": st.countries[a]})
        for kind in PACTS:
            offer = st[f"pact_offer:{kind}"]
            st[f"pact_offer:{kind}"] = np.where((offer > 0) & (year - offer >= 8), 0.0, offer)

    def _reactions(self, ctx) -> None:
        """How countries nobody governs answer a government in the match (docs/specs/relations.md, decision 162):
        neighbours arm a little when it arms; large economies may sanction a war begun or a nuclear strike, and
        large democracies severe repression; sanctions are lifted when the cause has been gone for some years.
        With nobody governing nothing gives cause, so the usual course is untouched."""
        st, p, year, cat = ctx.state, ctx.params, ctx.year, self.catalogue
        governed = st["governed"] > 0
        if not governed.any():
            return
        free = ~governed

        def setting(block: str) -> np.ndarray:
            return st[f"setting:{block}"] if block in cat else np.zeros(len(governed))

        def act(k: int, block: str, new: float, before: float, g: int, because: str, target: bool) -> None:
            ctx.emit("policy_change", country=st.countries[k], magnitude=new - before,
                     data={"block": block, "setting": new, "before": before,
                           "target": st.countries[g] if target else None,
                           "in_answer_to": st.countries[g], "because": because})

        if "military" in cat:
            rise = np.where(governed, np.maximum(st["setting:military"], 0.0), 0.0)
            near = (st["land_border"] > 0) * rise[None, :]              # each country's governed neighbours' rises
            want = np.minimum(p["policy.arming_response"] * near.max(axis=1), 3.0)
            want = np.round(want * 2.0) / 2.0   # in half points, and in one step: one line of news, not four
            cur = st["setting:military"]
            new = np.where(np.abs(want - cur) >= 0.5, want, cur)
            for k in np.flatnonzero(free & (new != cur)):
                g = int(near[k].argmax()) if near[k].max() > 0 else int(np.flatnonzero(governed & (st["land_border"][k] > 0))[0])
                act(int(k), "military", float(new[k]), float(cur[k]), g, "arming" if new[k] > cur[k] else "disarming", False)
                st["setting:military"][k] = new[k]
                st["since:military"][k] = year

        if "sanctions" not in cat:
            return
        links, since = st["link:sanctions"], st["since_link:sanctions"]
        severity = np.maximum.reduce([setting("repression"), setting("group_exclusion"), np.maximum(-setting("elections"), 0.0)])
        began = np.zeros(len(governed), dtype=bool)
        struck = np.zeros(len(governed), dtype=bool)
        if "declare_war" in cat:
            began = ((st["link:declare_war"] > 0) & (st["since_link:declare_war"] == year)).any(axis=1)
        if "nuclear_strike" in cat:
            struck = ((st["link:nuclear_strike"] > 0) & (st["since_link:nuclear_strike"] == year)).any(axis=1)
        fighting = ((st["link:declare_war"] > 0) & (st["interstate_war"] > 0)).any(axis=1) if "declare_war" in cat else began
        cause = governed & (began | struck | fighting | (severity >= 0.5))
        calm = np.where(cause, 0.0, st["reaction_calm"] + 1.0)
        st["reaction_calm"] = np.where(governed, calm, 0.0)
        size = np.where(free, st["gdp_pc"] * st["population"], -1.0)
        powers = [int(k) for k in np.argsort(-size)[:8] if size[k] > 0]
        chance_war, chance_rep = ctx.rng.random(len(governed)), ctx.rng.random(len(governed))
        for g in np.flatnonzero(governed):
            for k in sorted({*powers, *(int(k) for k in np.flatnonzero(free & (links[:, g] > 0)))}):
                before = float(links[k, g])
                power = k in powers
                if power and (began[g] or struck[g]) and before < 1.0 and chance_war[k] < p["policy.sanction_war"]:
                    new, why = 1.0, "nuclear_strike" if struck[g] else "war"
                elif power and severity[g] >= 0.5 and before == 0.0 and st["polyarchy"][k] >= 0.5 \
                        and chance_rep[k] < p["policy.sanction_repression"] * severity[g]:
                    new, why = 0.5, "repression"
                elif before > 0.0 and calm[g] >= round(p["policy.calm_years"]):
                    new, why = 0.0, "calm"
                else:
                    continue
                links[k, g] = new
                since[k, g] = year
                act(k, "sanctions", new, before, int(g), why, True)

    @staticmethod
    def _room(st, channel: str, push: np.ndarray) -> np.ndarray | float:
        """Institutional pushes scale with the room a country had in 2025: opening an open country, or closing a
        closed one, does little. 1 at the middle of the scale, up to 1.5 at the far end, 0 at the near end."""
        if not channel.startswith("institution:"):
            return 1.0
        x0 = 1.0 / (1.0 + np.exp(-st[f"anchor:{channel.split(':', 1)[1]}"]))
        return np.where(push > 0, np.clip((1.0 - x0) / 0.5, 0.0, 1.5), np.clip(x0 / 0.5, 0.0, 1.5))

    def _group_share(self, st, i, country, block, name) -> float:
        """How much of the population a group block can move into or out of exclusion."""
        excluding = any(e.channel == "excluded_share" and e.central > 0 for e in block.effects)
        group = next((g for g in self.groups.get(country, []) if name and g["name"].lower() == name.lower()), None)
        if group is not None:
            already = group["status"] in EXCLUDED
            return 0.0 if already == excluding else float(group["size"])
        return self.typical_minority if excluding else float(st["excluded_share"][i])

    def _scales(self, st, cap) -> dict[str, np.ndarray]:
        lny = np.log(np.maximum(st["gdp_pc"], 100.0))
        return {
            "none": np.ones_like(cap),
            "poorer": np.clip(1.0 + 0.5 * (math.log(20000.0) - lny), 0.3, 2.5),
            "high_fertility": np.clip((st["fertility"] - 1.8) / 1.5, 0.0, 2.0),
            "resource_rich": np.clip(st["resource_share"] / 0.1, 0.0, 3.0),
            "weak_state": np.clip(2.0 * (1.0 - cap), 0.0, 2.0),
            # how much CO2 a dollar of income carries, beside the economies where carbon taxes were studied
            # (Europe: about 0.15 kg a dollar). A price on carbon collects, and costs, in proportion to it.
            "carbon_heavy": np.clip(st["co2_pc"] / np.maximum(st["gdp_pc"], 100.0) / CARBON_REFERENCE, 0.2, 8.0),
        }

    def _ideas(self, ctx, cap, penalty, channels) -> None:
        st = ctx.state
        cats = list(self.refs)
        for s in range(IDEA_SLOTS):
            keys = st[f"idea_key:{s}"]
            if not keys.any():
                continue
            strength, realised = st[f"idea_strength:{s}"], st[f"idea_realised:{s}"]
            for i in np.flatnonzero(keys):
                ref = self.refs[cats[int(st[f"idea_category:{s}"][i])]]
                ck = (ctx.seed, int(keys[i]), ref.category)
                if ck not in self._idea_cache:
                    self._idea_cache[ck] = idea_effects(ctx.seed, int(keys[i]), ref)
                ramp = ref.ramp * (1.0 + ref.capacity * (1.0 - cap[i]))
                rate = 1.0 - math.exp(-3.0 / ramp) if ramp > 0 else 1.0
                realised[i] = realised[i] + (strength[i] - realised[i]) * rate
                mult = max(0.1, 1.0 - ref.capacity * penalty * (1.0 - cap[i]))
                for ch, v in self._idea_cache[ck].items():
                    channels[ch][i] += realised[i] * v * mult
            st[f"idea_realised:{s}"] = realised

    def _fiscal(self, st, p, cap) -> None:
        spend = np.zeros(len(st.countries))
        rev = np.zeros(len(st.countries))
        for b in self.country_blocks:
            s = st[setting_field(b)]
            if b.fiscal == "spending":
                spend += s
            elif b.fiscal == "revenue":
                rev += s
            elif b.fiscal == "cost":
                spend += b.cost * s
            elif b.fiscal == "carbon":
                rev += s * st["co2_pc"] / np.maximum(st["gdp_pc"], 100.0) * 100.0
            elif b.fiscal == "tariff":
                rev += np.clip(s * st["trade_openness"] * 0.35, -1.5, 5.0)
        for b in self.pair_blocks:
            if b.fiscal == "aid":   # money given: it leaves one budget and enters another, and nothing more is assumed
                give = np.maximum(st[link_field(b)], 0.0)                      # [giver, receiver], % of the giver's GDP
                size = np.maximum(st["gdp_pc"] * st["population"], 1.0)
                offered = (give * size[:, None]).sum(axis=0) / size             # % of the receiver's GDP
                taken = np.minimum(1.0, AID_MOST / np.maximum(offered, 1e-9))   # a country can take only so much
                spend += (give * taken[None, :]).sum(axis=1)
                rev += offered * taken
                st["aid_received"] = offered * taken
        for s in range(IDEA_SLOTS):
            spend += np.where(st[f"idea_key:{s}"] != 0, st[f"idea_strength:{s}"] * p["policy.idea_cost"], 0.0)
        st["policy_spending"] = spend
        st["policy_revenue"] = rev
        if "military" in self.catalogue:
            st["military_spending"] = np.maximum(st["military_spending_start"] + st["setting:military"] / 100.0, 0.0)

    def _report(self, ctx, channels) -> None:
        """Every four years, each country's policy effects by channel, for the broadcast and researchers."""
        st = ctx.state
        for i, c in enumerate(st.countries):
            pushed = {ch: round(float(v[i]), 5) for ch, v in channels.items() if abs(v[i]) > 1e-6}
            if pushed:
                ctx.emit("effect", country=c, data={"kind": "policy_channels", "channels": pushed})
