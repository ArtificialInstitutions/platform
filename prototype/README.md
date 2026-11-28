# Prototype (November 2026)

The first concept: a rule-based world model of 195 countries run by idealised AI governments, with a website that shows 100 futures, a live year-by-year run, maps and per-country dashboards.

## Known limits

The engine leans toward positive AI outcomes. Its AI governments are idealised, good trends are built in, several negative forces are missing, and the human baseline is frozen. The research design and the engine principles in `CLAUDE.md` exist to fix this. Phase 1 reuses the data pipeline, the map and the live-run machinery, and replaces the rules.

## Run the website

```bash
cd prototype/site
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Rebuild the data

Sources are listed in `data/sources.json`, and coverage in `data/coverage.md`. Two large raw files are not stored in the repository; download them first.

```bash
cd prototype
bash scripts/fetch_raw.sh
python3 scripts/build_dataset.py .
python3 scripts/check_dataset.py .
python3 scripts/prep_sim_data.py .
```

`data/raw/github/vdem_1990plus.csv` is a 1990-onward extract of the V-Dem v16 country-year dataset.

## Contents

| Path | What it is |
| --- | --- |
| `scripts/build_dataset.py` | Merges raw sources into `data/countries.json` and the time series |
| `scripts/check_dataset.py` | Sanity checks against known totals and cross-sources |
| `scripts/prep_sim_data.py` | Builds the simulation's starting state, marking estimated values |
| `data/` | Processed dataset, time series for backtesting, map geometry |
| `site/engine.js` | The rule-based engine, run in web workers |
| `site/index.html` | The website |
