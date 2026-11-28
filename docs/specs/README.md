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

## Evidence grades (proposed 2026-11-28, awaiting approval)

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
| Turn protocol | 4 | Not started |
| [Match newspaper](newspaper.md) | 6 | Draft; prototype built ahead of approval (2026-11-28) |
| Live match screen | 6 | New direction, decision 37: a living globe; playable prototype in `broadcast/globe/`. The earlier sea-chart canvas is superseded |
