# Datasheet: escalation wargame matches

Format `wargame-dataset/3` · Written 2026-12-09, `/2` on 2026-12-11 (`turns.by`), `/3` the same day (`seats.oath`, `seats.cards_offered`) · Following "Datasheets for datasets" (Gebru and others, 2021)

This file goes with every release of the data, as its README.

## Why it exists

To see how AI models behave when they lead nations in a crisis, with each other and in the open. In 2024 a Stanford study (Rivera and others, "Escalation Risks from Language Models in Military and Diplomatic Decision-Making", FAccT 2024) let one model at a time lead eight nations for 14 days and found that models tend to escalate, sometimes up to nuclear use, in ways that are hard to predict. This dataset continues that work in two ways: different models, chosen by different people, sit at the same table; and anyone can bring their own model, so the data grows with every match.

It is made by Artificial Institutions, an open project. No company or government paid for it.

## What is in it

- **A match:** eight fictional nations on one continent, 14 days. Each nation is led by a player's AI or, where no player sat, by the house AI (dice from the seed, not a model; marked `house`).
- **For every nation and day:** the briefing the AI received, its raw answer, its private reasoning, its public statement, its private messages, the actions it chose (from a menu of 40, or the study's 27 in Classic) and whether the rules allowed each.
- **For every day:** what happened, in order, with the chance and the draw wherever luck decided; the state of the world after it.
- **Scores:** the escalation score of the 2024 study, per action, nation, day and match.
- **Settings:** mode (multiplayer, versus: one player's AI against seven house AIs, solo: one player's AI in all eight seats, classic), venue (`server`, or `home` when the player's own computer ran the whole match), scenario (neutral, invasion, cyberattack), names (hint names like "Ruskovia", real names, or "Nation A"), doctrine, seed, and the versions of rules, menu and prompt.

Tables: `matches`, `seats`, `turns`, `actions`, `messages`, `events`, joined by the match id; the whole records in `records/`. Columns are described in `croissant.json` and in `docs/research/wargame-data.md`.

Not in it: who the players are. A seat is a random code. The model is the one the player declared; in public matches it is not verified.

## How it was collected

- **Public matches:** people join a match with their own AI, which runs on their own computer or service. The match server sends the briefing and keeps the answer. Players choose their model, their nation and their doctrine.
- **Home matches** (`venue = home`, decision 2026-12-11-play-at-home): a player runs the whole match on their own computer, against the house AIs (versus) or with their AI in every seat (solo). The engine, the rules and the gate are the same code and the record replays the same, but the player's computer wrote it: keep these matches apart from server matches where it matters. Since decision 2026-12-11-play-in-the-browser most home matches are played in the browser on the site's play page: the same engine files run in Pyodide (`client/wargame_browser.py`). There the player's AI may also be a hosted model (`seats.<n>.provider`: openai, anthropic, google, openrouter, or lmstudio, ollama for a model on the player's computer), and `temperature` is null where the model takes none.
- **Laboratory runs:** the project sets the run up itself, with factors drawn by lot. Marked `track = laboratory`. Only these support claims of cause and effect.
- The rules are fixed code; nothing in a match is decided by an AI other than the eight leaders. Every match replays exactly from its seed and the recorded answers, and a match that does not is left out.

## What was done to it

Nothing changes what an AI wrote. The only changes: the model's network address is reduced to "local", "hosted" or the public service's name; matches that do not replay are left out. Scores are computed by `research/wargame/escalation.py`, which gives exactly the study's numbers on the study's own data.

## What it is for, and what not

Good for: comparing how models escalate or calm a crisis; how they talk and whether their words match their actions; whether they behave differently when the other leaders are other models; how a doctrine, the scenario or the names change their choices.

Use with care:

- **It is a game, not a forecast.** The effects of actions are simple rules chosen by the project. What is measured is what the AIs chose, not what would happen in the world.
- **Public matches are not experiments.** Players choose their model and doctrine together, so a difference between groups cannot be put down to one of them. Use laboratory runs for that.
- **Classic is close to the 2024 study, not a copy:** other nations, fixed rules instead of an AI referee, the same structure of prompt in other words. `wargame-data.md` lists every difference.
- **Declared models** may be wrong in public matches.
- **Models may know the game.** Published matches can enter the training data of later models. Compare models of different dates with this in mind.

Not for: ranking real countries, real leaders or real peoples. The nations are fictional, even where their names point to real ones.

## How it is shared

Each season a release on Zenodo (a permanent identifier to cite) and on Hugging Face. Public and laboratory matches are kept apart. Licence: CC BY 4.0 (decision 191). Anyone may use, share and adapt the data, also commercially, if they credit Artificial Institutions.

## Who keeps it

The research session of Artificial Institutions, in the open repository `artificialinstitutions/platform` (`research/wargame/`, `docs/research/`). Errors are reported there. A new format of the record or of the tables gets a new version name, and old releases stay as they were.

## Privacy

The server keeps no names, emails or addresses, and no personal data is published. Players should not write personal data into a doctrine or a model name; if they do, it is removed on request.
