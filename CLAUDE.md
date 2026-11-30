# Working on Artificial Institutions

Artificial Institutions is a game and research project: players write a constitution with their own AI (local or hosted), that AI governs a real country for 48 simulated years alongside other players' AIs, and every match produces open research data. The project owner decides; propose options and trade-offs, don't assume.

## Where things are

- What the game is: the design doc (link in `README.md`).
- How and when: the build plan (link in `README.md`).
- Why: `docs/decision-log.md`. Add an entry for every decision the owner makes.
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

More than one Claude session works on this repository at the same time: one on the engine and the game's rules, one on the design. Each reads this file. To stay out of each other's way:

- **Start every task from `main`.** Fetch, then branch from `origin/main`. Do not build on another session's unmerged branch unless the owner asks.
- **One branch per task, one session per branch.** Never push to a branch another session opened.
- **Lanes.** The engine session owns `engine/`, `science/`, `client/`, `docs/specs/`, `docs/reports/` and `docs/research/`. The design session owns `broadcast/` and `design/`. A change outside your lane goes in its own pull request and says why.
- **The match record is the only thing the lanes share.** Screens read a match record (`docs/specs/game-loop.md`; `python3 engine/scripts/play_match.py` writes one) and nothing else from the engine. If a screen needs something the record does not hold, ask for it in `docs/backlog.md`; do not work it out in the page. If the engine changes the record, it changes the record's format name and says so in the pull request.
- **Shared files** (`docs/decision-log.md`, `docs/backlog.md`, `README.md`, this file): add lines, do not rewrite another session's. Take a decision's number from `main` when you open the pull request; if two pull requests took the same number, the later one renumbers.
- **Every decision the owner makes goes in the decision log**, whichever chat it was made in.
- **Small pull requests, merged often.** A stack of unmerged pull requests leaves the other session working on an old world.
- **Every file brought in from outside** (maps, textures, models, fonts, sounds) is listed with its source and licence in a README beside it.
- **Hand-over.** Each session keeps one status note in the Claude project and reads the other's before it starts: `claude/engine-v0-status.md` for the engine, `claude/design-brief.md` for the design. The repository is the record; the notes point to it.

## Engine principles (non-negotiable)

- **Neutral.** No school of thought is favoured by construction. Every policy building block carries both its benefits and its costs, with effect sizes from research and a range where economists disagree.
- **Evidence-graded.** Every mechanism cites its sources and carries a grade: strong, moderate, contested or design choice.
- **One gate for AI input.** AI turns enter only through the policy interpreter. World modules never see an AI's raw text.
- **AIs never see the score or the engine's rules.** They see what a real government sees.
- **Swappable modules.** All modules use one interface, so variants and deeper versions can replace them.
- **Exactly replayable.** All randomness flows from a match seed. Every decision, cause and effect is recorded in one event log.
- **Tested against history.** Each block, each module and the whole world are tested against real data from 1990 to 2025.
