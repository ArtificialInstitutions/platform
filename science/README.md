# Science layer

Where the engine's numbers come from. Heavy estimation runs here, offline; the
engine only reads the result, a versioned parameter library. Match results never
flow back into these estimates.

```
fetch_raw.sh          download the raw sources the shell can reach into raw/ (not committed)
build_panel.py        raw/ -> data/panel.csv (country-years) and data/world.csv
build_sources.py      raw/new/ (files supplied by hand) -> data/ and benchmarks/
build_start.py        data/ -> engine/src/world_engine/library/start-2025.json (the 2025 world)
estimate/             one script per part of the world, plus run_all.py
reports/validation.md methods, results and out-of-sample tests, regenerated each run
sources.json          every dataset: citation, DOI, version, licence, retrieval date, use
write_sources.py      sources.json and the engine's evidence -> docs/data/sources.md and literature.md
```

To rebuild everything from scratch:

```
./fetch_raw.sh
python3 build_panel.py
python3 build_sources.py         # needs the hand-supplied files in raw/new/, listed below
python3 estimate/run_all.py      # about 2 minutes
python3 build_start.py
python3 write_sources.py
```

`run_all.py` writes `engine/src/world_engine/library/science-<version>.json`:

- `parameters`: every number with its unit, central value, range, grade
  (strong, moderate, contested, design choice) and evidence.
- `joint`: coefficients estimated together, stored as rows drawn together
  (bootstrap or sampling distribution), so a simulated world never combines
  values that do not fit the data together.
- `tables`: curves and resampling pools (fertility and life-expectancy paths,
  real yearly institutional changes).

## Sources

The full list, with citations and licences, is `sources.json`, rendered as
`docs/data/sources.md`. Studies cited as evidence are collected from the engine
itself into `docs/data/literature.md`, so the list never falls behind the code.
Add a dataset to `sources.json` in the same pull request that starts using it.

Files supplied by hand, in `raw/new/` (the shell cannot reach their sites):

| File | Dataset | Becomes |
| --- | --- | --- |
| `GEDEvent_v26_1.csv` | UCDP Georeferenced Event Dataset 26.1 | `data/conflict_ucdp.csv`, `data/interstate_ucdp.csv` |
| `EPR-2021.csv` | Ethnic Power Relations 2021 | `data/epr_groups.csv`, `data/epr_country.csv` |
| `IMF-WEO.csv` | IMF World Economic Outlook, October 2026 | `data/imf_weo.csv` |
| `WPP2024_Summary-of-Results.pdf` | UN World Population Prospects 2024, Summary of Results (Annex Table A.2) | `benchmarks/wpp2024_population.csv` |
| `fair-calibration-record.json` | FaIR calibration v1.6.0, Zenodo record (metadata only) | not used yet |

Country codes: UCDP and EPR use Gleditsch-Ward numbers, mapped to ISO codes by
name in `build_sources.py` (`data/gw_to_iso3.csv`), with explicit overrides and
a check that no two countries collapse into one.

## Known gaps

Listed at the end of each section of `reports/validation.md`. The main ones:

- Age structure is rebuilt from 1950-2025 history; the UN's single-age data
  (WPP 2024 CSVs) would replace the rebuild.
- Ethnic Power Relations ends in 2021.
- Climate uses the IPCC carbon-budget rule until FaIR is integrated; that
  needs the calibration CSVs from the FaIR v1.6.0 record, not the full archive.
