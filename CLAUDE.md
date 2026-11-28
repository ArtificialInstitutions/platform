# Working on Artificial Institutions

Artificial Institutions is a game and research project: players write a constitution with their own AI (local or hosted), that AI governs a real country for 100 simulated years alongside other players' AIs, and every match produces open research data. The project owner decides; propose options and trade-offs, don't assume.

## Where things are

- What the game is: the design doc (link in `README.md`).
- How and when: the build plan (link in `README.md`).
- Why: `docs/decision-log.md`. Add an entry for every decision the owner makes.
- What's next: `docs/backlog.md`. Park new ideas under "Not now" instead of starting them.
- Specs: `docs/specs/`, one per module, using the template in `docs/specs/README.md`.
- `prototype/`: the November 2026 concept. Its engine is known to be biased toward positive AI outcomes; reuse its data pipeline and presentation, not its rules.

## Working rules

- Spec before code. A module's spec is approved by the owner before implementation starts.
- Phases end at gates, not dates. Check the current phase in `docs/backlog.md`.
- Work on a branch and open a pull request; never commit straight to `main`.
- No secrets, API keys, recovery codes or personal data in the repository.
- Write in English, in plain words.

## Engine principles (non-negotiable)

- **Neutral.** No school of thought is favoured by construction. Every policy building block carries both its benefits and its costs, with effect sizes from research and a range where economists disagree.
- **Evidence-graded.** Every mechanism cites its sources and carries a grade: strong, moderate, contested or design choice.
- **One gate for AI input.** AI turns enter only through the policy interpreter. World modules never see an AI's raw text.
- **AIs never see the score or the engine's rules.** They see what a real government sees.
- **Swappable modules.** All modules use one interface, so variants and deeper versions can replace them.
- **Exactly replayable.** All randomness flows from a match seed. Every decision, cause and effect is recorded in one event log.
- **Tested against history.** Each block, each module and the whole world are tested against real data from 1990 to 2025.
