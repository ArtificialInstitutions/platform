import numpy as np

from world_engine import GroupIndex, Level
from world_engine.data import load_starting_state
from world_engine.regions import MEDITERRANEAN


def test_all_countries_and_the_whole_mediterranean(starting):
    state, _ = starting
    assert len(state.countries) == 195
    assert len(MEDITERRANEAN) == 22
    assert set(MEDITERRANEAN) <= set(state.countries)


def test_world_population_matches_the_un(starting):
    state, _ = starting
    assert 8.0e9 < state["population"].sum() < 8.4e9


def test_every_country_field_is_filled_and_traceable(starting):
    state, prov = starting
    for f in state.schema:
        if f.level is Level.COUNTRY:
            assert not np.isnan(state[f.name]).any(), f.name
            assert prov[f.name].source, f.name


def test_estimated_values_are_flagged(starting):
    state, prov = starting
    mco, ita = state.index["MCO"], state.index["ITA"]
    assert prov["gdp_pc"].estimated[mco]
    assert not prov["gdp_pc"].estimated[ita]


def test_land_borders_are_symmetric(starting):
    state, _ = starting
    b = state["land_border"]
    assert np.array_equal(b, b.T)
    assert b[state.index["ESP"], state.index["FRA"]] == 1
    assert b[state.index["ITA"], state.index["EGY"]] == 0


def test_group_values_wait_for_their_data(starting):
    state, prov = starting
    assert prov["group_population"].missing
    assert np.isnan(state["group_population"]).all()


def test_identity_groups_multiply_the_group_slots():
    countries = ["AAA", "BBB"]
    gi = GroupIndex.build(countries, {"AAA": ["first", "second"]})
    assert gi.slots == 60
    assert gi.groups_in(0) == 60 and gi.groups_in(1) == 30
    assert gi.identity_names[1] == ("whole population",)


def test_starting_state_accepts_identity_groups():
    state, _ = load_starting_state(identities={"CYP": ["group one", "group two"]})
    assert state.groups.groups_in(state.index["CYP"]) == 60
    assert state.groups.groups_in(state.index["ITA"]) == 30
