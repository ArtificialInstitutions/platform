"""The comparison behind a possible win rule: the same world with and without governments."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import usual_course as u  # noqa: E402
from world_engine.build import build_engine  # noqa: E402


def test_the_usual_course_is_the_same_world_with_the_same_luck(monkeypatch):
    monkeypatch.setattr(u, "YEARS", 12)
    engine = build_engine()
    usual, again, governed = u.century(engine, 3, False), u.century(engine, 3, False), u.century(engine, 3, True)
    assert all(np.array_equal(usual[c], again[c]) for c in usual)
    assert not np.array_equal(governed["TUN"], usual["TUN"])      # a government that acts leaves a trace
    assert np.abs(governed["GRC"] - usual["GRC"]).max() < 0.5     # one that changes nothing barely differs
