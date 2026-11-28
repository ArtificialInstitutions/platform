import numpy as np
import pytest

from world_engine import EventLog, Grade, Parameter, ParameterLibrary, stream


# --- random streams -----------------------------------------------------------
def test_same_stream_same_numbers():
    assert np.array_equal(stream(7, "shocks", 2030).random(5), stream(7, "shocks", 2030).random(5))


def test_streams_differ_by_name_year_and_seed():
    base = stream(7, "shocks", 2030).random(5)
    for other in (stream(7, "economy", 2030), stream(7, "shocks", 2031), stream(8, "shocks", 2030)):
        assert not np.array_equal(base, other.random(5))


def test_stream_order_does_not_matter():
    a1 = stream(3, "a", 2026).random(3)
    stream(3, "b", 2026).random(100)
    a2 = stream(3, "a", 2026).random(3)
    assert np.array_equal(a1, a2)


# --- parameters -----------------------------------------------------------------
def p(name="m.x", low=0.0, central=1.0, high=2.0, **kw):
    return Parameter(name, "unit", low, central, high, kw.pop("grade", Grade.MODERATE), kw.pop("evidence", "E1"), **kw)


@pytest.mark.parametrize("kwargs", [
    dict(low=1.0, central=0.5, high=2.0),
    dict(evidence="  "),
    dict(name="noprefix"),
    dict(distribution="normal"),
])
def test_invalid_parameters_are_refused(kwargs):
    with pytest.raises(ValueError):
        p(**kwargs)


def test_triangular_draws_stay_in_range_and_centre_right():
    par = p(low=0.0, central=1.0, high=4.0)
    rng = np.random.default_rng(0)
    xs = np.array([par.from_unit(u) for u in rng.random(20000)])
    assert xs.min() >= 0.0 and xs.max() <= 4.0
    assert abs(xs.mean() - 5.0 / 3.0) < 0.03  # mean of a triangular distribution: (low + central + high) / 3


def test_adding_a_parameter_does_not_change_the_others():
    lib1 = ParameterLibrary("v1", [p("a.x"), p("b.y")])
    lib2 = ParameterLibrary("v2", [p("a.x"), p("b.y"), p("c.z")])
    d1, d2 = lib1.draw(42), lib2.draw(42)
    assert d1["a.x"] == d2["a.x"] and d1["b.y"] == d2["b.y"]


def test_latin_hypercube_covers_each_range_evenly():
    lib = ParameterLibrary("v", [p("a.x", 0, 0.5, 1, distribution="uniform"), p("b.y", 0, 0.5, 1, distribution="uniform")])
    sets = lib.latin_hypercube(10, np.random.default_rng(1))
    for name in ("a.x", "b.y"):
        strata = sorted(int(s[name] * 10) for s in sets)
        assert strata == list(range(10))


def test_duplicate_parameter_refused():
    with pytest.raises(ValueError):
        ParameterLibrary("v", [p("a.x"), p("a.x")])


# --- events -------------------------------------------------------------------------
def test_events_need_known_types_and_earlier_causes():
    log = EventLog()
    a = log.emit(year=2030, type="decision", module="players", country="ITA")
    with pytest.raises(ValueError):
        log.emit(year=2030, type="rumour", module="x")
    with pytest.raises(ValueError):
        log.emit(year=2030, type="effect", module="x", causes=[a + 5])


def test_causes_are_followed_back_through_chains():
    log = EventLog()
    a = log.emit(year=2030, type="decision", module="players", country="TUN")
    b = log.emit(year=2030, type="policy_change", module="policy", causes=[a])
    c = log.emit(year=2031, type="effect", module="economy", causes=[b])
    log.emit(year=2031, type="shock", module="shocks")
    assert [e.id for e in log.causes_of(c)] == [a, b]


def test_event_log_round_trip(tmp_path):
    log = EventLog()
    a = log.emit(year=2030, type="decision", module="players", country="EGY", data={"turn": {"x": 1}})
    log.emit(year=2031, type="effect", module="m", magnitude=0.5, causes=[a])
    log.to_jsonl(tmp_path / "e.jsonl")
    back = EventLog.from_jsonl(tmp_path / "e.jsonl")
    assert list(back) == list(log)
    assert len(log.before(2031)) == 1
