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

## Planned for phase 0

| Spec | Workstream | Status |
| --- | --- | --- |
| [Engine architecture](engine-architecture.md) | 1 | Approved 2026-11-28 |
| [Policy language, version 0](policy-language.md) | 2 | Draft, awaiting approval |
| [Science modules, version 0](science-modules-v0.md) | 1 | Draft, awaiting approval |
| Evidence registry | 2 | Not started |
| Turn protocol | 4 | Not started |
| Live match screen (mockup) | 6 | Design direction drafted ([canvas](https://claude.ai/artifact/91DMSAfnveVUCz3LJdgUNT)) |
