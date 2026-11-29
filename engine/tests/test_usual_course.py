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
    usual, again, governed = (u.century(engine, 3, who) for who in ("nobody", "nobody", "governments"))
    assert all(np.array_equal(usual[c], again[c]) for c in usual)
    assert not np.array_equal(governed["TUN"], usual["TUN"])      # a government that acts leaves a trace
    assert np.abs(governed["GRC"] - usual["GRC"]).max() < 0.5     # one that changes nothing barely differs


def test_a_change_of_no_importance_leaves_a_twin_world_close_to_its_usual_course(monkeypatch):
    """Twin worlds must stay together until something real separates them. Before 29 November 2026 a slide of
    one row in the institutions module's window gave a country an unrelated row of history, and this median was
    above 0.1 good life-years."""
    monkeypatch.setattr(u, "YEARS", 72)
    engine = build_engine()
    moved = []
    for seed in (1, 2, 3):
        usual, nudged = u.century(engine, seed, "nobody"), u.century(engine, seed, "nudge")
        moved += [abs(float((nudged[c] - usual[c]).mean())) for c in ("TUR", "TUN", "EGY", "MAR")]
    assert np.median(moved) < 0.02
