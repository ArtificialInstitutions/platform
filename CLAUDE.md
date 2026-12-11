# Working on Artificial Institutions

Artificial Institutions is a game and research project: players write a constitution with their own AI (local or hosted), that AI governs a real country for 48 simulated years alongside other players' AIs, and every match produces open research data. The project owner decides; propose options and trade-offs, don't assume.

## Where things are

- What the game is: the design doc (link in `README.md`).
- How and when: the build plan (link in `README.md`).
- Why: `docs/decisions/`, one file per decision (decisions 1 to 200 are in `docs/decision-log.md`). Add a file for every decision the owner makes.
- What's next: `docs/backlog.md`. Park new ideas under "Not now" instead of starting them.
- Specs: `docs/specs/`, one per module, using the template in `docs/specs/README.md`.
- `prototype/`: the November 2026 concept. Its engine is known to be biased toward positive AI outcomes; reuse its data pipeline and presentation, not its rules.
- The look: the note `claude/design-brief.md` in the Claude project, until the design is in this repository.

## Working rules

- Spec before code. A module's spec is approved by the owner before implementation starts.
- Phases end at gates, not dates. Check the current phase in `docs/backlog.md`.
- Work on a branch and open a pull request; never commit straight to `main`.
- No secrets, API keys, recovery codes or personal data in the repository.
- Write in English, in plain words.

## Several sessions at once

Four Claude sessions work on this repository at the same time. Each reads this file.

| Session | Its side of the project | Its folders | Its note in the Claude project |
| --- | --- | --- | --- |
| Main | The engine and the game's rules. It also oversees the whole project and coordinates the others | `engine/`, `science/`, `client/`, `docs/specs/`, `docs/reports/` | `claude/engine-v0-status.md` |
| Design | What the game looks like | `broadcast/`, `design/` | `claude/design-brief.md` |
| Research | The data a match produces for research: what is kept, how it is described and archived, the studies run on it, and the checking of every source the engine cites | `research/`, `docs/research/`, `docs/data/`, `science/literature.json` | `claude/research-status.md` |
| Launch | Going live and bringing people in: who it is for, what is said in public, the site's words, the community, how the project pays for itself | `launch/` | `claude/launch-status.md` |

To stay out of each other's way:

- **Start every task from `main`.** Fetch, then branch from `origin/main`. Do not build on another session's unmerged branch unless the owner asks.
- **One branch per task, one session per branch.** Never push to a branch another session opened.
- **Stay in your folders.** A change outside them goes in its own pull request and says why. If you need something from another session's side, ask for it in `docs/backlog.md`; do not build it yourself.
- **The match record is what the engine gives everyone else.** Screens, studies and public pages read a match record (`docs/specs/game-loop.md`; `python3 engine/scripts/play_match.py` writes one) and nothing else from the engine. If the engine changes the record, it changes the record's format name and says so in the pull request.
- **What is said in public follows the research.** Nothing public claims more than `docs/research/validity.md` allows, and nothing public promises what is not built.
- **Shared files** (`docs/backlog.md`, `README.md`, this file): add lines, do not rewrite another session's. Before you push, merge the latest `main` into your branch.
- **Every decision the owner makes is a new file** in `docs/decisions/` (`YYYY-MM-DD-short-name.md`, see its README), whichever chat it was made in. Never add to the numbered table in `docs/decision-log.md`: it is closed at 200, because a shared running number made pull requests clash.
- **A question for the owner** is a new file in `docs/decisions/open/`, in your pull request, with the options and the one you propose. The main session puts it on the owner's decision desk (a private page of the owner); when it is answered, the open file is deleted and the decision file added.
- **Small pull requests, merged often.** A stack of unmerged pull requests leaves the other sessions working on an old world.
- **Every file brought in from outside** (maps, textures, models, fonts, sounds, data) is listed with its source and licence in a README beside it.
- **Hand-over.** Keep your note in the Claude project current and read the others' before you start. The repository is the record; the notes point to it.

The main session, as coordinator: reads every pull request for what it means to the other sides; keeps the decision log and the backlog free of contradictions; tells the owner, when asked, what changed and what is waiting. It does not decide for the owner and does not do the other sessions' work.

## Engine principles (non-negotiable)

- **Neutral.** No school of thought is favoured by construction. Every policy building block carries both its benefits and its costs, with effect sizes from research and a range where economists disagree.
- **Evidence-graded.** Every mechanism cites its sources and carries a grade: strong, moderate, contested or design choice.
- **One gate for AI input.** AI turns enter only through the policy interpreter. World modules never see an AI's raw text.
- **AIs never see the score or the engine's rules.** They see what a real government sees.
- **Swappable modules.** All modules use one interface, so variants and deeper versions can replace them.
- **Exactly replayable.** All randomness flows from a match seed. Every decision, cause and effect is recorded in one event log.
- **Tested against history.** Each block, each module and the whole world are tested against real data from 1990 to 2025.
