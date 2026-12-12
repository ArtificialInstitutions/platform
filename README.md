# Artificial Institutions

Artificial Institutions is a game and a research project. Players write a constitution together with their own AI. That AI then governs a real country for 48 simulated years, alongside other players' AIs, in a world model built on real data. Every match produces open data on what AI governments decide under the constitutions people write, and on what followed in this world model. It says nothing about which policies work in the real world.

Artificial Institutions is the name of the project; the game's own name is still open.

## Status

**Phase 0: foundations.** Goal: every part has a spec, and the tools and data are ready. See the [backlog](docs/backlog.md).

## Documents

| Document | What it holds |
| --- | --- |
| [Design](https://claude.ai/artifact/JEGuuzLi1bJhywHjP7XD5a) | What the game is: constitutions, matches, scoring, watching, modes, guardrails, research use |
| [Build plan](https://claude.ai/artifact/GMJ7DaTu82qxKQAuYiZAWj) | How and when: workstreams, phases and gates, engine blueprint, validation |
| [Research design](https://claude.ai/artifact/25ZoZTuB6JhwgynTFTAbH9) | Research questions, hypotheses and methods |
| [Decision log](docs/decision-log.md) | What was decided, and why |
| [Backlog](docs/backlog.md) | What comes next, by phase and workstream |
| [Specs](docs/specs/README.md) | One spec per module, written before its code |

The first three are private working documents for now; the decisions they led to are in `docs/decisions/` and `docs/decision-log.md`.

## Repository layout

| Folder | Contents |
| --- | --- |
| `docs/` | Decision log, backlog, specs, data coverage |
| `engine/` | The world engine: core machinery and tests ([README](engine/README.md)) |
| `client/` | The player's side: lets a model on your own machine govern a country ([README](client/README.md)) |
| `prototype/` | The November 2026 concept: data pipeline, rule-based engine, website |

Folders for the game and research arrive with the phases that build them.

## How we work

1. **Always playable.** Build a thin version of the whole game first, then deepen it.
2. **Gates, not dates.** A phase ends when its test passes.
3. **Spec before code.** Every module gets a one-page spec first.
4. **One source of truth per question.** Design doc for what, build plan for how and when, decision log for why, backlog for what's next.
5. **A "not now" list.** Ideas that arrive mid-phase are parked, not started.
6. **Tested against reality.** No mechanism enters the engine without real data it must reproduce.
7. **One goal per phase.**

Changes go through branches and pull requests; `main` only receives reviewed work.

## Open source

The code is under the MIT licence ([LICENSE](LICENSE)); the open data is under CC BY 4.0. Files from outside keep their own licences: see [NOTICE.md](NOTICE.md).

- Play: https://artificialinstitutions.org
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security problems: [SECURITY.md](SECURITY.md)
- Contact: artificialInstitution@proton.me
