import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from world_engine import Engine, World  # noqa: E402
from world_engine.data import load_starting_state  # noqa: E402


@functools.lru_cache(maxsize=1)
def _starting():
    return load_starting_state()


@pytest.fixture
def starting():
    state, prov = _starting()
    return state.copy(), prov


@pytest.fixture
def make_world(starting):
    def make(modules, seed=1, strict=True, **kw):
        engine = Engine(modules, strict=strict)
        state = starting[0].copy()
        return World(engine, state, engine.library("test"), seed, **kw)
    return make
