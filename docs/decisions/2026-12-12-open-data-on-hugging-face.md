# The open record is published on Hugging Face, rebuilt every night

- Date: 2026-12-12
- Decided by: the owner, decision card in the thread "Rethink the website structure"

Every night the GitHub Action that collects finished matches also builds the dataset (`research/wargame/export.py`: records, CSV tables, Croissant file, datasheet), one zip of it and a small `stats.json` of counts, and uploads them to a Hugging Face dataset. The address is kept in `launch/open-data.json`. `/research/` reads the counts from `stats.json` and links the download there.

Why: the repository is private, so GitHub cannot serve the files to the public; Hugging Face is where AI researchers look for data, it is free, reads the Croissant file, and the data plan (`docs/research/data-plan.md`) already names it. Options not taken: serving the files from the table server; counts only, with no download.
