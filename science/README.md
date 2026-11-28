# Science layer

Where the engine's numbers come from. Heavy estimation runs here, offline; the
engine only reads the result, a versioned parameter library. Match results never
flow back into these estimates.

```
fetch_raw.sh          download the raw sources into raw/ (not committed)
build_panel.py        raw/ -> data/panel.csv (country-years) and data/world.csv
estimate/             one script per part of the world, plus run_all.py
reports/validation.md methods, results and out-of-sample tests, regenerated each run
```

To rebuild everything from scratch:

```
./fetch_raw.sh
python3 build_panel.py
python3 estimate/run_all.py      # about 2 minutes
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

- V-Dem v16 (country-year dataset, 1789-2025), including its external variables
  (Maddison income, population, fertility, life expectancy, civil war).
- Our World in Data: CO2 and energy datasets (Global Carbon Budget, Energy
  Institute, Maddison Project).
- The prototype's sourced 2025 cross-section (`prototype/site/countries.json`).

## Known gaps

Listed at the end of each section of `reports/validation.md`. The main ones:
no age structure yet (UN WPP), no identity groups yet (Ethnic Power Relations),
conflict data stop in 2006 (UCDP not yet reachable), no public-finance data
(IMF), and climate uses the IPCC carbon-budget rule until FaIR is integrated.
