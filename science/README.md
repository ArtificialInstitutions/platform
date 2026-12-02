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
literature.json       every study the engine cites: found or not, claim checked or not, what the check found
write_sources.py      the two files above and the engine's evidence -> docs/data/sources.md and literature.md
raw_manifest.py       fingerprints of the raw inputs (raw.sha256); the build scripts stop if a file differs
requirements.txt      the package versions the estimates were last made with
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

Fetched by `fetch_raw.sh` for the political currents of the constitution writer (2 December 2026):

| File | Dataset | Licence | Becomes |
| --- | --- | --- | --- |
| `raw/vparty.RData` | V-Party, Varieties of Party Identity and Organization, V-Dem Institute, as shipped in the R package `vdemdata` (github.com/vdeminstitute/vdemdata) | V-Dem's data licence (CC BY-SA 4.0, as the main session remembers it; to verify); cite Lührmann and others 2020 | `data/party_families.csv` |
| `raw/parlgov-partyfacts.csv` | ParlGov's party list with party families (Döring and Manow), as imported by Party Facts (github.com/hdigital/partyfactsdata, `import/parlgov/`) | Party Facts repository: MIT; ParlGov: cite Döring and Manow 2024 | `data/party_families.csv` |

`party_families.py` joins the two by country and party name and writes, per party family, the number of parties and the mean and spread of ten measured positions. `data/party_families.csv` holds only those averages, not the datasets. The Manifesto Project's own dataset could not be fetched (its site was down on 2 December 2026; the Zenodo record the owner sent could not be opened from this workspace).

Files supplied by hand, in `raw/new/` (the shell cannot reach their sites):

| File | Dataset | Becomes |
| --- | --- | --- |
| `GEDEvent_v26_1.csv` | UCDP Georeferenced Event Dataset 26.1 | `data/conflict_ucdp.csv`, `data/interstate_ucdp.csv` |
| `EPR-2021.csv` | Ethnic Power Relations 2021 | `data/epr_groups.csv`, `data/epr_country.csv` |
| `IMF-WEO.csv` | IMF World Economic Outlook, October 2026 | `data/imf_weo.csv` |
| `WPP2024_Summary-of-Results.pdf` | UN World Population Prospects 2024, Summary of Results (Annex Table A.2) | `benchmarks/wpp2024_population.csv` |
| `WPP2024_GEN_F01_DEMOGRAPHIC_INDICATORS_COMPACT.xlsx` | UN World Population Prospects 2024, demographic indicators | `benchmarks/wpp2024_medium.csv` |
| `fair/*.csv` | FaIR calibration v1.6.0: the eleven small files | not used yet |
| `fair-calibration-record.json` | FaIR calibration v1.6.0, Zenodo record (metadata only) | not used yet |

Country codes: UCDP and EPR use Gleditsch-Ward numbers, mapped to ISO codes by
name in `build_sources.py` (`data/gw_to_iso3.csv`), with explicit overrides and
a check that no two countries collapse into one.

## Citations

A study cited in the engine's evidence needs an entry in `literature.json`; a test in the engine fails without one.
An entry is `unchecked` until the publication has been found (`exists`) and the figure or finding we attribute to it
has been read there (`claim checked`), with the date and the address. The checker should not be the writer: the
checks of 28 November 2026 were made by Claude against abstracts on the web, on evidence Claude had written, and
are to be spot-checked by a person. Of the first fifteen checked, seven were wrong in some way; see
`docs/data/literature.md`.

## Known gaps

Listed at the end of each section of `reports/validation.md`. The main ones:

- Age structure is rebuilt from 1950-2025 history; the UN's single-age data
  (WPP 2024 CSVs) would replace the rebuild.
- Ethnic Power Relations ends in 2021.
- Climate uses the IPCC carbon-budget rule until FaIR is integrated; that
  needs the calibration CSVs from the FaIR v1.6.0 record, not the full archive.
