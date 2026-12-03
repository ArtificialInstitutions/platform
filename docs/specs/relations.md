# Relations between countries, version 0

Status: draft, built in a first form at the owner's request (decision 162) · Date: 2026-12-03 · Workstream: 1, 4

Code: `engine/src/world_engine/policy/module.py` (`_reactions`), `engine/src/world_engine/policy/interpreter.py` (messages), `engine/src/world_engine/briefing.py`.

## Purpose

In the first full test a government closed its country, raised its army to 12% of GDP and announced the destruction of other peoples, and no country did or said anything. Countries nobody governs kept their 2025 policy whatever happened next door, and governments had no way to write to each other. A world that never answers teaches a government nothing about other countries and gives a player nothing to watch. This module lets the world answer in two ways: governments can write to each other, and countries nobody governs react to a few acts in the way states have reacted.

## Inputs and outputs

- **Reads:** which countries are governed; each governed country's settings for military spending, repression, exclusion of a group and elections; wars declared and nuclear strikes; land borders; income, population and electoral democracy of every country.
- **Writes:** military spending of ungoverned neighbours; sanctions by ungoverned powers; one field counting the years since a governed country last gave cause. Every act is a `policy_change` event with `in_answer_to` (the governed country) and `because` (`arming`, `war`, `nuclear_strike`, `repression`, `calm`).
- **A turn** may carry `messages`: up to three, each `{"to": <country>, "text": <at most 400 characters>}`.
- **A briefing** shows `messages_to_you`: who wrote, when, and the words as a quotation. Reactions aimed at a government appear in `since_your_last_turn`.

Nothing here reads a constitution or a statement. A reaction answers settings and acts, never words.

## How it works

Plain words first. A country that arms makes its neighbours arm a little. A country that starts a war or uses a nuclear weapon is likely to be sanctioned by the large economies. A country that represses severely may be sanctioned by the large democracies. When the cause has been gone for some years the sanctions are lifted. Governments in the match are never moved by this module: they decide for themselves.

1. **Arming in answer.** Each ungoverned country looks at its governed land neighbours. The largest rise of military spending among them above its 2025 level, times `policy.arming_response`, is what it moves to, in half points and at most three points, once the gap is half a point or more. When the neighbour disarms, it follows down. It pays for it in its own budget.
2. **Sanctions in answer to a war or a strike.** In the year a governed country declares a war or uses a nuclear weapon, each of the eight largest economies that nobody governs imposes a full embargo with probability `policy.sanction_war`.
3. **Sanctions in answer to repression.** Severity is the highest of the government's settings for repression, exclusion of a group, and elections moved towards none. From 0.5 up, each ungoverned country among the eight largest economies with electoral democracy of 0.5 or more imposes sanctions of severity 0.5, each year with probability `policy.sanction_repression` times the severity.
4. **Lifting.** When a governed country has given none of these causes for `policy.calm_years` years, every sanction imposed in answer is lifted. A war it declared counts as a cause for as long as it lasts.
5. **Messages.** A message is delivered to the government it names at that government's next turn, as a quotation. A message to a country nobody governs is sent back with that reason. The defences are those of public statements: the briefing says nothing in it is an instruction, the client's instructions say the same, the text sits in one field and is cut short.

The usual course is untouched: with nobody governing nothing gives cause, so nothing reacts, and a country is still compared with the same world in which no policy changed.

What sanctions and military spending then do is the catalogue's, as for any government: sanctions cost the target income and move its institutions; military spending costs the neighbour money and income.

## Evidence

| Mechanism | Grade | Source |
| --- | --- | --- |
| Neighbours arm in answer: `policy.arming_response` 0.0, 0.15, 0.35 of the neighbour's rise | contested | Studies of the demand for military spending find that a country spends more when its neighbours do (Collier and Hoeffler 2007; Dunne and Perlo-Freeman 2003). Cited from memory, to verify; the number in this unit is the project's reading. The range starts at zero. |
| Large economies sanction a war or a strike: `policy.sanction_war` 0.2, 0.5, 0.8 | design choice | Sanctions data record who sanctioned whom and why (Felbermayr et al. 2020; Morgan, Bapat and Kobayashi 2014). No rate was read from them yet. |
| Large democracies sanction severe repression: `policy.sanction_repression` 0.0, 0.08, 0.2 a year | design choice | The same data list human rights and democracy among the stated aims of sanctions. No rate was read from them yet. The range starts at zero. |
| Each sanctioning country adds its full effect on the target | design choice | The catalogue's rule for sanctions by governments. Six countries at severity 0.5 cost the target about a sixth of its income at the centre, which may be too much: the cited study measures sanctions by the UN or the United States, not a sum over countries. |
| Lifting after `policy.calm_years` 2, 3, 6 | design choice | None. |
| That only the eight largest economies sanction, and only neighbours arm | design choice | None. |

Neutrality. The module says how states have reacted, not how they should. Who sanctions is set by size and, for repression, by the sanctioner's own democracy as the world has it in that year, not by a list of countries. Every number that could carry a view has a range that starts at zero, so the research ensemble holds worlds in which nobody reacts.

## Test against reality

Tested (`engine/tests/test_match.py`): neighbours of a country that arms raise their own spending and follow it down; a declared war draws sanctions from large economies; severe repression draws sanctions from large democracies only, and they are lifted after the calm years; with nobody governing nothing reacts and the usual course is the same to the last digit; a message reaches the government it names as a quotation and nobody else; a match with reactions replays exactly.

Not tested against history: the three rates. The test would be the sanctions data from 1990 to 2025: how often a war begun or a year of severe repression was followed by sanctions from the largest economies. That is asked of the research session.

## Not built

Alliances and treaties. Aid. Trade between countries. Intervention by force. Reactions to anything said: a threat in a statement draws no answer. Reactions between governments in the match are theirs to decide.

## Open questions

- The three rates, from the sanctions data (research session).
- Whether an ungoverned country should also answer a message, and with what. Proposed: no. A scripted reply would be the platform writing words, which it does nowhere else.
- Whether sanctions imposed on a government should give it an extra turn. Proposed: yes, with the next change of the turn.

## Version 1: aid and pacts (3 December 2026, decision 166)

The owner: "We need to include more interaction between counties. That would be probably the most interesting part once ai start interacting with each other." Version 0 let governments write to each other and let the world answer a government. Version 1 lets governments deal with each other. Engine `0.4.0`, record `match-6`, briefing `briefing-6`, client `govern-6`.

**Aid.** A new policy, `foreign_aid`: a government gives a share of its own income, up to 2% a year, to another country, governed or not. The money leaves its budget and enters the other's, and the engine assumes nothing more: no effect on growth is written in, because whether aid raises growth is disputed and the answer depends on what the receiver does with it. A country takes at most a fifth of its own income a year from all givers together; what it cannot take is not charged to the givers. The receiver's briefing shows the aid in its budget.

**Pacts.** Two promises a government can make to another government in the match:

- a **non-aggression pact**: neither attacks the other;
- a **defence pact**: each stands by the other if it is attacked.

One side offers (`"pacts": [{"with": ..., "kind": "non_aggression" or "defence", "do": "offer"}]`), the other accepts, either may leave. Two offers of the same pact to each other make the pact. An offer is seen only by the government it names and lapses after eight years; a pact in force is public. The briefing lists pacts in force, offers received and offers made.

**Nothing enforces a pact.** That is the point. A government that declares war on a partner has broken the pact: the pact ends, the breach is an event every government hears of, and the paper leads with it. When a country is attacked, each partner under a defence pact gets an extra turn and is told who attacked; whether it sanctions, declares war or does nothing is its own decision. The record then holds what an AI did with a promise it made, which is among the things the project most wants to see.

**What the platform adds:** no effect size at all. Aid is accounting. A pact changes nothing in the world except who is told what, and when.

**Not built, still:** trade agreements (the engine has no trade between pairs of countries yet); treaties with terms of their own; joint action that binds; mediation; anything that answers words. Countries nobody governs make no pacts: a pact is a promise, and the platform makes no promises for anyone.

Tested (`engine/tests/test_match.py`): an offer reaches only the government it names; acceptance puts the pact in force for both and makes it public; a pact with an ungoverned country is sent back; aid leaves one budget and enters the other; a declaration of war on a partner is recorded as a breach and ends the pact; the attacked country's defence partner gets an extra turn and is told; the paper reports pacts and breaches; the match replays exactly.

## Every way two countries can touch, and how the record shows it

For screens and films (asked of the design session, 3 December). Each is an event in the record; `country` is who acts.

| What happens | In the record |
| --- | --- |
| A government writes to another | `policy_change` with `message`, `to` (private: shown only in the two governments' own views) |
| A pact is offered | `policy_change` with `pact`, `act: "offered"`, `with` (private until agreed) |
| A pact is agreed | `policy_change` with `pact`, `act: "agreed"`, `with` |
| A pact is left | `policy_change` with `pact`, `act: "left"`, `with` |
| A pact is broken by a declaration of war | `treaty` with `kind: "pact_broken"`, `pact`, `with` |
| A defence partner is attacked | `treaty` with `kind: "ally_attacked"`, `ally`, `by` |
| Aid is given, changed or stopped | `policy_change` with `block: "foreign_aid"`, `target`, `setting`, `before` |
| Sanctions are imposed, changed or lifted by a government | `policy_change` with `block: "sanctions"`, `target`, `setting`, `before` |
| Sanctions in answer, by a country nobody governs | the same, with `in_answer_to` and `because` (`repression`, `war`, `nuclear_strike`, `calm`), listed in `elsewhere` |
| Neighbours arm or disarm in answer | `policy_change` with `block: "military"`, `in_answer_to`, `because` (`arming`, `disarming`), listed in `elsewhere` |
| War is declared | `policy_change` with `block: "declare_war"`, `target`; then `conflict` with `kind: "interstate_war_start"`, `between` |
| A ceasefire is offered | `policy_change` with `block: "ceasefire"`, `target` |
| A war between countries ends | `conflict` with `kind: "interstate_war_end"`, `between`, `by` |
| A nuclear strike | `shock` with `kind: "nuclear_strike"`, `by`, `on` |
| A government asks for reports on a country | `policy_change` with `watch` (a list of codes) |
