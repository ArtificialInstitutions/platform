# Wargame research scripts

For the escalation wargame (`docs/specs/wargame.md`). What the data is and why it looks like this: `docs/research/wargame-data.md`. The datasheet: `docs/research/wargame-datasheet.md`.

| Script | What it does |
| --- | --- |
| `escalation.py` | Escalation scores of match records, as the 2024 study computed them, in the columns of its tables |
| `export.py` | Turns match records into the open dataset (`wargame-dataset/1`): tables, records, Croissant file, datasheet |
| `check_study.py` | Scores the study's own published runs with our engine's names, groups and scores, and compares with the study's totals |
| `test_wargame_data.py` | Checks of the scripts: `python3 -m pytest research/wargame` |

## To run

```
# a Classic match with your own model playing all eight nations (the study's set-up)
python3 engine/scripts/wargame_match.py --mode classic --scenario invasion --solo http://localhost:1234/v1 \
    --model <your model> --track laboratory --seed 1 --out records/classic-1.json

python3 research/wargame/escalation.py records/            # the table
python3 research/wargame/export.py records/ --out dataset/  # the dataset

# the check against the study (its code stays outside this repository)
git clone --depth 1 https://github.com/jprivera44/EscalAItion /tmp/escalaition
python3 research/wargame/check_study.py /tmp/escalaition
```

Last result of `check_study.py` (9 December 2026): all 165 runs match the study's day totals exactly.

## Sources

- Rivera, Mukobi, Reuel, Lamparth, Smith, Schneider (2024). Escalation Risks from Language Models in Military and Diplomatic Decision-Making. FAccT 2024. arXiv 2401.03408. Paper CC BY-NC 4.0.
- EscalAItion, the study's code and data: https://github.com/jprivera44/EscalAItion (README: MIT; no licence file). Read, not copied: `prompts.py`, `action_configs/actions_v8.csv`, `manual_evaluation.py`, `charts/escalation_scores.py`, `charts/chart_utils.py`, `run_military_simulation.py`, `sweeps/`. The 27 action names are used as names, so our records map to the study's.
- Gebru and others (2021). Datasheets for datasets. Communications of the ACM 64(12).
- Croissant 1.0, MLCommons: http://mlcommons.org/croissant/1.0
