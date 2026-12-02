"""The figures a government is shown about its own country. One list, so that the briefing and the standing
rules of a government (which may read only what the government is shown) cannot drift apart.

A government does not see every figure as it is (decision 123). The first estimate of a year's growth is wrong
by some tenths of a point and is corrected later; a government acts on the first estimate. `first_estimate`
gives the error for a figure, a country and a year: the same in a briefing and for a standing rule, and the
same again when a match is replayed. The true figures stay in the record's series, so both are kept."""
import zlib

import numpy as np


SEEN = (  # name in the briefing, field of the world state, multiplier, decimals
    ("population_millions", "population", 1e-6, 2),
    ("share_under_15_percent", "share_under_15", 100, 1),
    ("share_65_and_over_percent", "share_65_plus", 100, 1),
    ("children_per_woman", "fertility", 1, 2),
    ("life_expectancy_years", "life_expectancy", 1, 1),
    ("income_per_person_dollars", "gdp_pc", 1, 0),
    ("income_growth_percent_a_year", "gdp_pc_growth_recent", 100, 2),
    ("extreme_poverty_percent", "extreme_poverty", 100, 1),
    ("inequality_gini_0_to_1", "gini", 1, 3),
    ("years_of_schooling", "schooling", 1, 1),
    ("life_satisfaction_0_to_10", "life_satisfaction", 1, 2),
    ("public_debt_percent_of_gdp", "debt", 1, 1),
    ("primary_budget_balance_percent_of_gdp", "primary_balance", 1, 1),
    ("military_spending_percent_of_gdp", "military_spending", 100, 2),
    ("co2_tonnes_per_person", "co2_pc", 1, 2),
    ("low_carbon_electricity_percent", "low_carbon_share_electricity", 100, 1),
    ("electoral_democracy_0_to_1", "polyarchy", 1, 3),
    ("civil_liberties_0_to_1", "civil_liberties", 1, 3),
    ("freedom_of_expression_0_to_1", "free_expression", 1, 3),
    ("rule_of_law_0_to_1", "rule_of_law", 1, 3),
    ("judicial_constraints_0_to_1", "judicial_constraints", 1, 3),
    ("political_corruption_0_to_1", "political_corruption", 1, 3),
    ("population_excluded_from_power_percent", "excluded_share", 100, 1),
    ("homicides_per_100000", "homicide_rate", 1, 1),
)

# The spread of the first estimate's error, in the figure's own unit. Growth of national income is revised by
# about half a point on average in rich countries and by more elsewhere (general knowledge of the revisions
# of national accounts; the sizes are to be measured from real revisions, as decision 123 asks, and until
# then this is a design choice). Other figures are shown as they are.
FIRST_ESTIMATE = {"income_growth_percent_a_year": 0.5}


def first_estimate(seed: int, year: int, country: int, name: str) -> float:
    """The error of the first estimate of one figure: what is shown minus what is true."""
    spread = FIRST_ESTIMATE.get(name)
    if not spread:
        return 0.0
    rng = np.random.default_rng([int(seed) % 2 ** 32, int(year), int(country), zlib.crc32(name.encode())])
    return float(rng.standard_normal()) * spread
