import numpy as np
import pytest

from fakes import Grow, Policy, Shocks
from world_engine import Engine, VersionMismatch, World


def test_same_seed_same_world(make_world):
    a = make_world([Policy(), Shocks(), Grow()], seed=11).run(30)
    b = make_world([Policy(), Shocks(), Grow()], seed=11).run(30)
    assert a.checksum() == b.checksum()
    assert list(a.log) == list(b.log)


def test_different_seed_different_world(make_world):
    a = make_world([Grow()], seed=11).run(10)
    b = make_world([Grow()], seed=12).run(10)
    assert a.checksum() != b.checksum()


def test_adding_a_module_does_not_change_another_modules_luck(make_world):
    alone = make_world([Grow()], seed=5).run(20)
    with_shocks = make_world([Shocks(), Grow()], seed=5).run(20)
    assert np.array_equal(alone.state["gdp_pc"], with_shocks.state["gdp_pc"])
    assert alone.params["grow.rate"] == with_shocks.params["grow.rate"]


def test_decisions_are_logged_and_linked_to_their_effects(make_world):
    world = make_world([Policy()])
    world.run(2)
    world.submit("ITA", {"military_spending": 0.03})
    world.step()
    change = world.log.of_type("policy_change")[0]
    decision = world.log.causes_of(change.id)[0]
    assert decision.type == "decision" and decision.country == "ITA"
    assert decision.data["turn"] == {"military_spending": 0.03}
    assert world.state["military_spending"][world.state.index["ITA"]] == pytest.approx(0.03)


def test_turns_must_be_plain_data_for_a_known_country(make_world):
    world = make_world([Policy()])
    with pytest.raises(KeyError):
        world.submit("ATL", {"x": 1})
    with pytest.raises(TypeError):
        world.submit("ITA", {"x": object()})


def test_turns_are_bounded_finite_and_copied(make_world):
    """A turn comes from a player's own AI: it cannot flood the log, break the log's JSON, or change afterwards."""
    world = make_world([Policy()])
    with pytest.raises(ValueError, match="bytes"):
        world.submit("ITA", {"statement": "x" * 100_000})
    with pytest.raises(ValueError):
        world.submit("ITA", {"military_spending": float("nan")})
    deep = here = {}
    for _ in range(50_000):
        here["a"] = {}
        here = here["a"]
    with pytest.raises(ValueError, match="deep"):
        world.submit("ITA", deep)
    turn = {"military_spending": 0.02}
    world.submit("ITA", turn)
    turn["military_spending"] = 0.99
    world.step()
    assert world.log.of_type("decision")[0].data["turn"] == {"military_spending": 0.02}


def _scripted(make_world, seed=3):
    world = make_world([Policy(), Shocks(), Grow()], seed=seed)
    for year, country, value in [(2026, "ESP", 0.02), (2031, "EGY", 0.05), (2037, "TUR", 0.01)]:
        world.run_until(year)
        world.submit(country, {"military_spending": value})
    return world


def test_replay_from_a_snapshot_is_exact(make_world):
    straight = _scripted(make_world).run_until(2043)
    full = _scripted(make_world).run_until(2050)
    replayed = full.replay_to(2043)
    assert replayed.checksum() == straight.checksum()
    assert list(replayed.log) == list(straight.log)


def test_a_record_that_no_longer_replays_is_caught(make_world, tmp_path):
    """Every term's fingerprint is kept with the world, so a changed snapshot, a changed turn or a platform that
    computes differently is noticed instead of passing as the same match."""
    world = _scripted(make_world).run_until(2050)
    assert world.verify() is None
    world.save(tmp_path)
    loaded = World.load(tmp_path, world.engine, world.library)
    assert loaded.checksums == world.checksums and loaded.verify() is None
    loaded.inputs[2031]["EGY"] = {"military_spending": 0.5}  # history rewritten after the fact
    assert loaded.verify() == 2033


def test_snapshots_are_taken_at_the_start_of_every_term(make_world):
    world = make_world([Grow()]).run(12)
    assert sorted(world.snapshots) == [2025, 2029, 2033, 2037]


def test_save_and_load_continue_exactly(make_world, tmp_path):
    straight = _scripted(make_world).run_until(2045)
    half = _scripted(make_world).run_until(2040)
    half.save(tmp_path / "w")
    loaded = World.load(tmp_path / "w", half.engine, half.library)
    loaded.run_until(2045)
    assert loaded.checksum() == straight.checksum()
    assert list(loaded.log) == list(straight.log)


def test_a_world_refuses_a_different_engine(make_world, tmp_path):
    world = make_world([Grow()]).run(2)
    world.save(tmp_path / "w")
    class GrowV2(Grow):
        variant = "v2"
    other = Engine([GrowV2()])
    with pytest.raises(VersionMismatch):
        World.load(tmp_path / "w", other, other.library("test"))
