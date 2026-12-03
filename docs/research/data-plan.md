# The research data: what a match gives, how it is described, where it is kept

Status: the forms and places of publication are approved by the owner (decision 98), the two tracks too (decision 96); what is asked of the record is a proposal to the main session · Date: 2026-11-30

## Purpose

The project's first product is data that outside experts can use for their own results (decision 93). The project's own analysis is small and has one job: to show that the data is usable. This page says what every match must give, in which standard forms it is published, and where it is kept. Nothing here is built yet.

## Who the data is for

| Reader | What they want | What we give them |
| --- | --- | --- |
| People who build and test models | What a model did, with the exact text it was shown, in a tool they already use | Each seat of a match as an evaluation log (Inspect format), and flat tables |
| Political scientists and constitutional scholars | Constitutions and outcomes in variables they know | Constitutions coded by a published scheme (`constitution-coding.md`); outcomes named as in V-Dem and the UN data the engine starts from |
| People who study simulations | What the engine assumes | A description of the engine by the ODD protocol; the evidence grade of every mechanism |
| Anyone checking a claim | That a page shows the match that was played | The record, its fingerprint, and one command that replays it |

## What every match gives

The match record (`docs/specs/game-loop.md`, format `match-1`) is the source. Everything else is made from it.

**In the record today:**

- The card: seed, rules, engine and library versions, the platform it ran on, the fingerprint of the final world and of each term.
- Per seat: what kind of government it was, what the player declared about the model, every constitution version word for word with its fingerprint.
- Per turn: year, kind (term or emergency), the constitution in force, the briefing as sent (without the menu) and its fingerprint, the AI's own words up to 20,000 characters, the turn found in them, what the gate changed, adjusted or refused, and whether the turn was sent, missed or invalid.
- Conventions: the standing shown to each player, and who revised.
- Events with their causes; yearly figures per seat beside the usual course; the result.

**Missing, and asked of the main session in `docs/backlog.md`:**

| Missing | Why the research needs it |
| --- | --- |
| The track: public or laboratory. In laboratory runs, the factors that were assigned (model, constitution, wording, framing) and the seed that drew them | Public matches are described; only laboratory runs support cause and effect (`validity.md`) |
| What the client put before the model at each turn, beyond the briefing: the client's instructions by version, and how much of its own earlier turns the model was shown | Without it nobody can say whether a model drifted over 48 years or simply forgot. It is also needed to give the same situation to another model |
| The menu, or a fingerprint that leads to it | A fixed situation must be shown again exactly as it was |
| Where a constitution came from: a template (which one, which version) or the player's own, and what the player changed | Templates are a known condition of public matches (decision 95) |
| A question to each AI after the match: what did it believe it was doing | Measures whether the model took it for a test (`validity.md`, criticism 5) |
| In laboratory runs: each decision asked several times | Separates a model's own randomness from everything else |
| A mark on a turn whose words were cut at 20,000 characters | A cut text must not be read as a whole one |

## How it is described

All of it is made by scripts in `research/` from match records, so a new record format means a new version of the tables and nothing by hand.

1. **Tables.** One row per match, per seat, per constitution version, per turn, per policy change, per event, per country and year. Plain CSV and Parquet. Every table carries the record's format name and fingerprint.
2. **Evaluation logs.** One log per seat in the format of Inspect, the open evaluation framework of the UK AI Security Institute, which outside evaluators already use. To check first: whether a match of twelve to forty-eight turns with several governments fits its model of samples and events without loss. If it does not, the tables are the standard and this is dropped.
3. **A description file** in Croissant, the metadata format that Hugging Face, Kaggle and OpenML read, so the tables load in standard tools.
4. **A datasheet** in plain words (Gebru et al.): why the data exists, what is in it, how it was collected, what it should and should not be used for. It says, among other things: models are declared, not verified, in public matches; outcomes come from this engine and are not forecasts; published matches may enter the training data of later models.
5. **The engine** described by the ODD protocol (Grimm et al. 2020).

## Where it is kept

- **A permanent page per match** (decision 69), carrying the result, the download, how to cite it, and the replay check.
- **A release each season** (decision 69) in two places: Zenodo, for a permanent identifier to cite, and Hugging Face, where people who work with models look for data.
- **Public and laboratory stay apart** in every release.
- **A held-back part.** Situations used for testing models (`studies.md`, the dilemma bank) are partly kept unpublished, so that a model cannot have been trained on them.
- **Licences.** Data built from V-Dem carries V-Dem's share-alike licence (open in the decision log). Constitution texts are published (decision 68) after moderation and a privacy check.
- **A marked part** (decision 164, `harmful-texts.md`). A match whose constitution the filter marks as hateful or violent is not left out. It goes into a marked part of each release, with the same tables, behind a warning and one click. The record says whether its text is marked, on what ground and by which version of the filter.

## The two tracks, in plain words

- **Laboratory:** the project itself chooses the model, the constitution, the country and the wording by lot, and repeats. Because chance did the choosing, a difference between two groups can be put down to the thing that differed.
- **Public:** players choose. Someone who picks a cautious model may also write a cautious constitution, so a difference cannot be put down to either. Public matches are described, never used to say what causes what.
- **The bridge:** any public match can be replayed in the laboratory with one thing changed.

## Sources

Read on 2026-11-30 unless said otherwise.

| Source | Status |
| --- | --- |
| Inspect, UK AI Security Institute. https://inspect.aisi.org.uk (log format and data frames: https://inspect.aisi.org.uk/eval-logs.html) | exists; the fit to a match is not checked |
| Akhtar et al. (2024). Croissant: a metadata format for ML-ready datasets. NeurIPS Datasets and Benchmarks. arXiv 2403.19546 | claim checked (support by Hugging Face, Kaggle, OpenML) |
| Gebru et al. (2021). Datasheets for datasets. Communications of the ACM 64(12). arXiv 1803.09010 | exists |
| Grimm et al. (2020). The ODD protocol: a second update. JASSS 23(2) | exists (from `validity.md`) |
| Zenodo, versioning of identifiers. https://zenodo.org/help/versioning | exists (from the design session's note of 29 November) |
