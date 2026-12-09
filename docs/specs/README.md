# Specs

Every module or component gets a spec before its code is written, and the owner approves it. A spec fits on about one page.

## Template

```markdown
# <Name>

Status: draft | approved · Date: YYYY-MM-DD · Workstream: <number>

## Purpose
One paragraph: what it does and why the game needs it.

## Inputs and outputs
What it reads from the world state or other components, and what it writes.

## How it works
The method, in plain words first, then the detail.

## Evidence
Sources for every mechanism, each with a grade: strong, moderate, contested or design choice.

## Test against reality
The real data it must reproduce, and the pass criteria.

## Open questions
What still needs a decision, and who decides.
```

## Evidence grades (approved by the owner on 2026-11-30, decision 74)

The four grades were never defined, so the same evidence could be graded two ways. Proposed rule: the grade is about the number the engine uses, in the engine's unit, not about whether an effect exists.

| Grade | The number comes from |
| --- | --- |
| strong | several independent studies or a meta-analysis with designs that identify causes (experiments, natural experiments), agreeing within our range |
| moderate | an estimate on data: ours with an out-of-sample test, or at least one meta-analysis or causal study; credible studies do not disagree on the sign |
| contested | credible studies that disagree on the sign or by more than a factor of two; the range spans the disagreement |
| design choice | us: no study gives this number in this unit, including sizes we converted ourselves from a study's result |

Separately from its grade, every cited study has a status in `science/literature.json`: claim checked, exists, or unchecked.

## Planned for phase 0

| Spec | Workstream | Status |
| --- | --- | --- |
| [Engine architecture](engine-architecture.md) | 1 | Approved 2026-11-28 |
| [Policy language, version 0](policy-language.md) | 2 | Approved |
| [Science modules, version 0](science-modules-v0.md) | 1 | Approved |
| Evidence registry | 2 | Started without a spec: `science/literature.json` and its tests (2026-11-28); spec to follow |
| [Turn protocol, version 0](turn-protocol.md) | 4 | Draft; local play built ahead of approval at the owner's request (2026-11-29) |
| [Game loop](game-loop.md) | 4, 6 | Draft; built ahead of approval at the owner's request (2026-11-29) |
| [World engine, version 1: design](engine-v1-design.md) | 1 | Draft for the owner (2026-11-30): a tested core, a referee for unforeseen moves, links between countries, tests with pass marks set in advance |
| [Escalation wargame](wargame.md) | 1, 4 | Approved 2026-12-09 (decision 189); rules engine built |
| [Match newspaper](newspaper.md) | 6 | Draft; prototype built ahead of approval (2026-11-28) |
| Live match screen | 6 | Direction set by the owner on 29 November (project note "Design brief": a hall, country models drawn like a comic, a seal for each governing AI). Not in the repository yet. `broadcast/globe/` and `broadcast/replay/` are earlier prototypes |
