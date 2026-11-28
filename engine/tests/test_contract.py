import pytest

from fakes import (EmitsUndeclared, Grow, ReadsUndeclared, Sneaky, WritesReadOnly,
                   WritesUndeclared, param)
from world_engine import ContractError, Engine, Module, Slot


@pytest.mark.parametrize("module", [ReadsUndeclared(), WritesUndeclared(), EmitsUndeclared()])
def test_undeclared_access_fails(make_world, module):
    world = make_world([module])
    with pytest.raises(ContractError):
        world.step()


def test_read_only_fields_cannot_be_changed_in_place(make_world):
    world = make_world([WritesReadOnly()])
    with pytest.raises(ValueError):
        world.step()


def test_strict_mode_catches_writes_behind_the_contract(starting):
    state = starting[0]
    engine = Engine([Sneaky(state)], strict=True)
    from world_engine import World
    world = World(engine, state, engine.library("t"), seed=1)
    with pytest.raises(ContractError):
        world.step()


def test_every_field_has_one_writer():
    class Grow2(Grow):
        name = "grow2"
        parameters = ()
    with pytest.raises(ContractError):
        Engine([Grow(), Grow2()])


def test_unknown_fields_are_refused():
    class Bad(Module):
        name, slot = "bad", Slot.HEALTH
        reads = frozenset({"no_such_field"})
    with pytest.raises(ContractError):
        Engine([Bad()])


def test_parameters_are_named_after_their_module():
    class Bad(Module):
        name, slot = "bad", Slot.HEALTH
        parameters = (param("other.x", 0, 1, 2),)
    with pytest.raises(ContractError):
        Engine([Bad()])


def test_modules_run_in_slot_order():
    class Late(Module):
        name, slot = "late", Slot.RECORD
    class Early(Module):
        name, slot = "early", Slot.POLICIES
    engine = Engine([Late(), Grow(), Early()])
    assert [m.name for m in engine.modules] == ["early", "grow", "late"]
