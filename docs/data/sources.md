# Data sources

Every dataset the science layer and the engine use, with its citation, version, licence and use. Generated from `science/sources.json` by `science/write_sources.py`; edit the JSON, not this page. Entries marked "to verify" were written from general knowledge and are checked against the source before publication.

## In use

### V-Dem Country-Year Dataset v16

Coppedge, M., Gerring, J., Knutsen, C. H., Lindberg, S. I., Teorell, J., Altman, D., Angiolillo, F., Bernhard, M., Cornell, A., Fish, M. S., Fox, L., Gastaldi, L., Gjerløw, H., Glynn, A., Good God, A., Hicken, A., Kinzelbach, K., Krusell, J., Marquardt, K. L., McMann, K., Mechkova, V., Medzihorsky, J., Neundorf, A., Paxton, P., Pemstein, D., Pernes, J., von Römer, J., Seim, B., Sigman, R., Skaaning, S.-E., Staton, J., Sundström, A., Tannenberg, M., Tzelgov, E., Wang, Y., Wig, T., Wilson, S., and Ziblatt, D. (2026). V-Dem Country-Year Dataset v16. Varieties of Democracy (V-Dem) Project.

- DOI: 10.23696/vdemds26
- Where: https://v-dem.net/data/the-v-dem-dataset/
- Version: v16 (1789-2025), via the vdemdata R package on GitHub
- Licence: CC BY-SA 4.0, checked 2026-11-28 on the V-Dem dataset page: attribution required, and derivative products are distributed under the same licence
- Retrieved: 2026-11-28
- Used for:
  - Nine democracy and governance indices (start values, institutions model)
  - Civil war 1950-1988 (e_civil_war)
  - Coup attempts
  - Resource income
  - Life expectancy, fertility and education history (external variables)
  - Growth, conflict and institutions estimates
- Files: `science/raw/vdem.RData`, `science/data/panel.csv`

### External variables inside V-Dem v16

As documented in the V-Dem v16 codebook: civil war and resource income from Haber, S. and Menaldo, V. (2011), Do natural resources fuel authoritarianism?, American Political Science Review 105(1); coups from Powell, J. M. and Thyne, C. L. (2011), Global instances of coups from 1950 to 2010, Journal of Peace Research 48(2); life expectancy, fertility and education from Gapminder and Clio Infra. Sources per variable to verify against the codebook.

- Where: https://v-dem.net/data/the-v-dem-dataset/
- Version: as included in V-Dem v16
- Licence: per original source
- Retrieved: 2026-11-28
- Used for:
  - Civil war onset 1950-1988
  - Coups
  - Resource dependence
  - Demographic history 1950-2025 for the age-structure rebuild
  - Fertility and life-expectancy paths
- Files: `science/data/panel.csv`

### Maddison Project Database 2023

Bolt, J. and van Zanden, J. L. (2024). Maddison style estimates of the evolution of the world economy: A new 2023 update. Journal of Economic Surveys, 1-41. Processed by Our World in Data.

- DOI: 10.1111/joes.12618
- Where: https://www.rug.nl/ggdc/historicaldevelopment/maddison/releases/maddison-project-database-2023
- Version: 2023 release (to 2022), via the Our World in Data CO2 dataset
- Licence: CC BY 4.0
- Retrieved: 2026-11-28
- Used for:
  - Income per person 1950-2022 (growth, conflict and energy estimates)
- Files: `science/raw/owid-co2-data.csv`, `science/data/panel.csv`

### Global Carbon Budget 2025 (fossil CO2 dataset v11)

Friedlingstein, P., O'Sullivan, M., Jones, M. W., et al. (2026). Global Carbon Budget 2025. Earth System Science Data, 18, 3211-3288. Data: Andrew, R. M. and Peters, G. P. (2026), The Global Carbon Project's fossil CO2 emissions dataset (2026v11), Zenodo. Processed by Our World in Data: Ritchie, H., Rosado, P. and Roser, M. (2023), CO2 and Greenhouse Gas Emissions.

- DOI: 10.5194/essd-18-3211-2026; dataset 10.5281/zenodo.23667912
- Where: https://github.com/owid/co2-data
- Version: OWID CO2 dataset, master branch
- Licence: CC BY 4.0
- Retrieved: 2026-11-28
- Used for:
  - Emissions per country (start values)
  - Carbon intensity estimates
  - Cumulative CO2 for warming
  - Population and GDP series in the panel
- Files: `science/raw/owid-co2-data.csv`

### Energy Institute Statistical Review of World Energy

Energy Institute, Statistical Review of World Energy (latest edition at retrieval). Processed by Our World in Data (energy dataset).

- Where: https://github.com/owid/energy-data
- Version: OWID energy dataset, master branch
- Licence: CC BY 4.0 (OWID processing); Energy Institute terms
- Retrieved: 2026-11-28
- Used for:
  - Low-carbon and fossil shares of energy in the panel
- Files: `science/raw/owid-energy-data.csv`

### UCDP Georeferenced Event Dataset (GED) Global 26.1

Sundberg, R. and Melander, E. (2013). Introducing the UCDP Georeferenced Event Dataset. Journal of Peace Research 50(4), 523-532. Högbladh, S. (2026). UCDP GED Codebook version 26.1. Department of Peace and Conflict Research, Uppsala University. Davies, S., Pettersson, T. and Öberg, M. (2026). Organized violence 1989-2025, and violent political protests. Journal of Peace Research.

- DOI: Davies et al. 2026: 10.1093/jopres/xjag046
- Where: https://ucdp.uu.se/downloads/
- Version: 26.1 (events 1989-2025)
- Licence: Free download without registration; the codebook requires citing Sundberg and Melander (2013) and the version number, and states no licence (checked 2026-11-28). Licence on the UCDP site to verify
- Retrieved: 2026-11-28, downloaded by the owner
- Used for:
  - Civil war 1989-2025 (onset and ending estimates, tested on 2010-2025)
  - Power-law of civil-war deaths
  - Wars between states: deaths and duration
  - Wars and conflict deaths under way at the start of 2026
- Files: `science/raw/new/GEDEvent_v26_1.csv (not committed)`, `science/data/conflict_ucdp.csv`, `science/data/interstate_ucdp.csv`

### Ethnic Power Relations (EPR) Core Dataset 2021

Vogt, M., Bormann, N.-C., Rüegger, S., Cederman, L.-E., Hunziker, P. and Girardin, L. (2015). Integrating Data on Ethnicity, Geography, and Conflict: The Ethnic Power Relations Data Set Family. Journal of Conflict Resolution 59(7), 1327-1342.

- DOI: 10.1177/0022002715591215 (to verify)
- Where: https://icr.ethz.ch/data/epr/core/
- Version: EPR Core 2021 (1946-2021)
- Licence: ETH Zürich ICR terms (to verify)
- Retrieved: 2026-11-28, downloaded by the owner
- Used for:
  - Identity groups of each country, their size and access to power
  - Excluded population share in the civil war model
  - Sizing the exclusion and power-sharing policies
- Files: `science/data/epr_groups.csv`, `science/data/epr_country.csv`

### IMF World Economic Outlook Database, October 2026

International Monetary Fund (2026). World Economic Outlook Database, October 2026 (dataset IMF.RES:WEO 9.0.0, published 13 October 2026). Washington, DC: IMF.

- Where: https://data.imf.org/
- Version: WEO 9.0.0, October 2026; actuals to 2025, projections 2026-2031
- Licence: IMF Copyright and Usage, Special Terms for Statistical Data (checked 2026-11-28): reuse, derivative works and publication allowed with attribution to the IMF and a note of any material change; commercial reuse needs permission (copyright@imf.org)
- Retrieved: 2026-11-28, downloaded by the owner
- Used for:
  - Public debt, primary balance and interest in 2025
  - Fiscal reaction estimate 1990-2025
  - Near-term growth outlook 2025-2030
- Files: `science/data/imf_weo.csv`

### UN World Population Prospects 2024: Summary of Results

United Nations (2024). World Population Prospects 2024: Summary of Results. UN DESA/POP/2024/TR/NO. 9. New York: United Nations.

- Where: https://population.un.org/wpp/
- Version: 2024 revision, medium scenario
- Licence: CC BY 3.0 IGO
- Retrieved: 2026-11-28, downloaded by the owner
- Used for:
  - Benchmark: world and country population in 2054 and 2100, and the peak (Table A2)
  - Benchmark: world fertility and life expectancy (Key messages)
- Files: `science/benchmarks/wpp2024_population.csv`

### Prototype 2025 cross-section (World Bank, UN, UNDP, WHR, SIPRI, UNODC, UCDP via Our World in Data)

See prototype/data/sources.json: World Bank World Development Indicators and Poverty and Inequality Platform (2025); UN World Population Prospects 2024; UNDP Human Development Report 2025; World Happiness Report; SIPRI Military Expenditure Database; UNODC homicide statistics; all processed by Our World in Data.

- Where: https://ourworldindata.org/
- Version: as assembled for the November 2026 prototype
- Licence: per source; mostly CC BY 4.0
- Retrieved: 2026-11
- Used for:
  - Most 2025 starting values: population, income, life expectancy, schooling, poverty, Gini, life satisfaction, HDI, five V-Dem indices, emissions, military spending, trade, homicide
- Files: `prototype/site/countries.json`, `prototype/data/sources.json`

### IPCC AR6 Working Group I

IPCC (2021). Summary for Policymakers. In: Climate Change 2021: The Physical Science Basis. Contribution of Working Group I to the Sixth Assessment Report of the Intergovernmental Panel on Climate Change. Cambridge University Press.

- DOI: 10.1017/9781009157896.001
- Where: https://www.ipcc.ch/report/ar6/wg1/
- Version: AR6 (2021)
- Licence: IPCC terms
- Retrieved: general knowledge, to verify
- Used for:
  - Warming per tonne of CO2 (TCRE)
  - Share of warming from other gases

### SIPRI Yearbook 2025: world nuclear forces

Stockholm International Peace Research Institute (2025). SIPRI Yearbook 2025, chapter on world nuclear forces.

- Where: https://www.sipri.org/yearbook
- Version: 2025
- Licence: SIPRI terms
- Retrieved: general knowledge, to verify
- Used for:
  - Which countries hold nuclear weapons, and how many

### Natural Earth 1:50m countries and land, via world-atlas 2.0.2

Natural Earth (public domain), as packaged by Bostock, M., world-atlas 2.0.2 (npm).

- Where: https://www.naturalearthdata.com/
- Version: 1:50m, world-atlas 2.0.2
- Licence: Public domain (Natural Earth); ISC (world-atlas)
- Retrieved: 2026-11-28
- Used for:
  - Coastlines and borders of the live-match chart (design)

### UN World Population Prospects 2024, demographic indicators

United Nations, Department of Economic and Social Affairs, Population Division (2024). World Population Prospects 2024, Online Edition. File GEN/F01: Demographic indicators, compact (POP/DB/WPP/Rev.2024/GEN/F01/Rev.1).

- Where: https://population.un.org/wpp/
- Version: 2024 revision, Rev.1
- Licence: CC BY 3.0 IGO, as stated in the file (read 2026-11-28)
- Retrieved: 2026-11-28, supplied by the owner
- Used for:
  - Benchmark: mid-year population, fertility, life expectancy and net migration of every country, medium variant 2024-2100, against which every ensemble is compared
  - Planned: re-estimating the pace of fertility decline and of rising life expectancy on the 1950-2023 estimates
- Files: `science/benchmarks/wpp2024_medium.csv`

## Planned

### FaIR calibration data v1.6.0 (fastmip v1)

Smith, C., Cummins, D. P., Fredriksen, H.-B., Nicholls, Z., Meinshausen, M., Allen, M., Jenkins, S., Leach, N., Mathison, C. and Partanen, A.-I. (2024). fair-calibrate v1.4.1: calibration, constraining, and validation of the FaIR simple climate model for reliable future climate projections. Geoscientific Model Development 17, 8569-8592. Data: Smith, C. (2026), fair calibration data v1.6.0, Zenodo.

- DOI: 10.5194/gmd-17-8569-2024; dataset 10.5281/zenodo.18828694
- Where: https://zenodo.org/records/18828694
- Version: calibration v1.6.0 for fair 2.2.4; 841-member posterior
- Licence: CC BY 4.0
- Retrieved: record metadata only, 2026-11-28; the data files are still needed
- Used for:
  - Replacing the TCRE climate rule with the FaIR climate model

