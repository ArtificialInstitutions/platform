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
