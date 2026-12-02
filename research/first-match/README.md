# The first real match, as data

The match of 1 December 2026: Gemma 4 12B (MLX, 4-bit) through LM Studio on the owner's machine, Italy, the
starter constitution, seed 2026. Report: `docs/research/first-match-2026-12.md`.

## Where the data comes from

- **The decisions** in `replay.py` were copied by the research session from LM Studio's server log of that
  evening, which the owner's "local AI" chat saved to the Claude project (`claude/first-real-test-server-log.txt`).
  For each turn it is the last answer the model gave. It is the owner's own data; nothing here comes from a
  third party.
- **The match record itself** (`match.json`) is on the owner's machine and was not read.
- **The test of the copy:** played in the engine of that evening (commit `2223a9b`), the decisions give the
  match sheet's figures exactly (Italy 63.374 against 64.575; defaults in 2050, 2066 and 2073).

## What is here

| | |
| --- | --- |
| `replay.py` | The decisions, and the match played again in any checkout of the repository |
| `fiscal.py` | Italy's budget year by year: the AI's programme and the engine's automatic response |
| `democracy_breakdown.py` | Falls of the democracy index in the engine and in the project's panel |
| `results/` | What the two scripts wrote |
| `tables/` | The match as played that evening, laid flat by `research/tables/match_tables.py` |

In `tables/` the government is named "scripted rule: the decisions of gemma-4-12b-it-mlx ..., played again",
because the tables were made from the replay. The columns that only a real model fills (client, temperature,
attempts, seconds, reasoning) are empty.

## To run

    git worktree add /tmp/that-evening 2223a9b
    python3 research/first-match/replay.py /tmp/that-evening /tmp/match.json     # the match as played
    python3 research/first-match/replay.py . /tmp/match-now.json                 # the same decisions today
    python3 research/tables/match_tables.py /tmp/match.json research/first-match/tables
    python3 research/first-match/fiscal.py research/first-match/results/fiscal.json
    python3 research/first-match/democracy_breakdown.py research/first-match/results/democracy_breakdown.json
