# Starting data: Mediterranean

22 countries. Each cell: S = sourced, E = estimated from similar countries.

| Field | Source | ALB | BIH | CYP | DZA | EGY | ESP | FRA | GRC | HRV | ISR | ITA | LBN | LBY | MAR | MCO | MLT | MNE | PSE | SVN | SYR | TUN | TUR | Estimated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| population | UN WPP 2024 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | 0 |
| population_growth | UN WPP 2024 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | 0 |
| gdp_pc | World Bank WDI | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| gdp_pc_growth_recent | Maddison Project via Our World in Data | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| life_expectancy | UN WPP 2024 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | 0 |
| schooling | OWID education | S | E | S | S | S | S | S | S | S | S | S | E | S | S | E | S | E | E | S | S | S | S | 5 |
| extreme_poverty | World Bank PIP | S | S | S | E | S | S | S | S | S | S | S | S | E | E | E | S | S | S | S | S | S | S | 4 |
| gini | World Bank PIP | S | S | S | E | S | S | S | S | S | S | S | S | E | E | E | S | S | S | S | S | S | S | 4 |
| life_satisfaction | World Happiness Report | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| hdi | UNDP HDR | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| civil_liberties | V-Dem v16 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| participatory_democracy | V-Dem v16 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| liberal_democracy | V-Dem v16 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| rule_of_law | V-Dem v16 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| political_corruption | V-Dem v16 | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| co2_pc | Global Carbon Budget | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| low_carbon_share_electricity | Energy Institute / Ember | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | S | S | S | S | S | 1 |
| low_carbon_share_energy | Energy Institute / Ember | E | E | S | S | S | S | S | S | S | S | S | E | E | S | E | E | E | E | S | E | E | S | 10 |
| military_spending | SIPRI | S | S | S | S | S | S | S | S | S | S | S | S | S | S | E | S | S | E | S | E | S | S | 3 |
| trade_openness | World Bank WDI | S | S | S | S | S | S | S | E | S | S | S | S | S | S | E | S | S | S | S | E | S | S | 3 |
| conflict_death_rate | UCDP | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | S | 0 |
| homicide_rate | UNODC | S | S | S | S | E | S | S | S | S | S | S | S | E | S | E | S | S | S | S | E | S | S | 4 |

## Not yet in the starting state

- `group_population` (group): Needs age structure (UN WPP), urbanisation and identity groups (Ethnic Power Relations); arrives with the demography and distribution specs.

## Countries with the most estimated values

- MCO: 18 of 22
- LBY: 4 of 22
- SYR: 4 of 22
- PSE: 3 of 22
- BIH: 2 of 22
