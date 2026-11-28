"""The full engine: science modules, policy language and the 2025 world."""
import numpy as np
import pytest

from world_engine import World
from world_engine.build import build_engine, build_library, build_world
from world_engine.policy import Catalogue, interpret
from world_engine.policy.catalogue import CHANNELS
from world_engine.policy.ideas import idea_effects, match_block, reference_classes


@pytest.fixture(scope="module")
def engine():
    return build_engine()


@pytest.fixture(scope="module")
def century(engine):
    w = build_world(seed=11, params="central", engine=engine, keep_snapshots=False)
    return w.run(100)


def twins(engine, turns, years=12, seed=5, country="FRA"):
    """Two worlds with the same seed and parameters: one with the turn, one without."""
    base = build_world(seed=seed, params="central", engine=engine, keep_snapshots=False)
    pol = build_world(seed=seed, params="central", engine=engine, keep_snapshots=False)
    for c, t in turns.items():
        pol.submit(c, t)
    return base.run(years), pol.run(years)


# ---------------------------------------------------------------- engine ----

def test_full_engine_keeps_its_contract(engine):
    strict = build_engine(strict=True)
    build_world(seed=1, engine=strict).run(3)  # raises if any module touches an undeclared field


def test_every_channel_has_a_reader(engine):
    reads = set().union(*(m.reads for m in engine.modules))
    unread = [ch for ch in CHANNELS if f"channel:{ch}" not in reads]
    assert not unread, f"channels nobody reads: {unread}"


def test_library_draws_whole_rows_of_joint_estimates(engine):
    lib = build_library(engine)
    assert lib.joint, "jointly estimated coefficients should travel together"
    group = lib.joint["conflict.onset"]
    values = lib.draw(3)
    row = np.array([values[n] for n in group.names])
    assert np.isclose(group.rows, row).all(axis=1).any()


def test_same_seed_same_world(engine):
    a = build_world(seed=3, engine=engine, keep_snapshots=False).run(10)
    b = build_world(seed=3, engine=engine, keep_snapshots=False).run(10)
    assert a.checksum() == b.checksum()
    c = build_world(seed=4, engine=engine, keep_snapshots=False).run(10)
    assert a.checksum() != c.checksum()


def test_replay_from_a_snapshot_is_exact(engine):
    w = build_world(seed=8, engine=engine)
    w.submit("EGY", {"policies": [{"block": "health", "setting": 2}],
                     "ideas": [{"text": "Every village elects a water council", "category": "institutions"}]})
    w.run(10)
    again = w.replay_to(w.year)
    assert again.checksum() == w.checksum()


def test_save_and_load(engine, tmp_path):
    w = build_world(seed=9, engine=engine).run(5)
    w.save(tmp_path / "w")
    back = World.load(tmp_path / "w", engine, build_library(engine))
    assert back.checksum() == w.checksum()
    back.run(4)
    w.run(4)
    assert back.checksum() == w.checksum()


# --------------------------------------------------------------- century ----

def test_a_century_stays_finite(century):
    for name, arr in century.state.arrays.items():
        if name in ("growth_residual", "survey_link", "satisfaction_residual", "hdi_ratio", "migration_rate",
                    "frontier_income", "group_population", "growth_outlook"):  # NaN by design where data are missing
            continue
        assert np.isfinite(arr).all(), f"{name} has non-finite values"


def test_a_century_is_plausible(century):
    ind = {e.year: e.data for e in century.log.of_type("indicator")}
    first, mid, last = ind[2026], ind[2075], ind[2125]
    assert 7.5 < mid["population_bn"] < 12.0
    assert 4.0 < last["population_bn"] < 13.0
    assert last["income_pc"] > first["income_pc"]
    assert 1.8 < ind[2100]["warming_c"] < 5.0
    assert 70 < last["life_expectancy"] < 95
    assert 0 <= last["extreme_poverty_bn"] < first["extreme_poverty_bn"]
    st = century.state
    assert ((st["extreme_poverty"] >= 0) & (st["extreme_poverty"] <= 1)).all()
    assert ((st["polyarchy"] > 0) & (st["polyarchy"] < 1)).all()


def test_a_century_runs_fast(engine):
    import time
    w = build_world(seed=2, engine=engine, keep_snapshots=False)
    t = time.perf_counter()
    w.run(100)
    assert time.perf_counter() - t < 15.0


# --------------------------------------------------------------- policies ---

def test_carbon_price_cuts_emissions(engine):
    base, pol = twins(engine, {"FRA": {"policies": [{"block": "carbon_price", "setting": 100}]}})
    i = base.state.index["FRA"]
    assert pol.state["co2_pc"][i] < 0.95 * base.state["co2_pc"][i]
    j = base.state.index["DEU"]
    assert pol.state["co2_pc"][j] == pytest.approx(base.state["co2_pc"][j], rel=1e-3)  # same luck; linked only via climate


def test_health_spending_raises_life_expectancy(engine):
    base, pol = twins(engine, {"NER": {"policies": [{"block": "health", "setting": 3}]}})
    i = base.state.index["NER"]
    assert pol.state["life_expectancy"][i] > base.state["life_expectancy"][i] + 0.5
    assert pol.state["extra_debt"][i] > base.state["extra_debt"][i] + 10  # and it is paid for


def test_cancelling_elections_lowers_democracy(engine):
    base, pol = twins(engine, {"FRA": {"policies": [{"block": "elections", "setting": -1}]}})
    i = base.state.index["FRA"]
    assert pol.state["polyarchy"][i] < base.state["polyarchy"][i] - 0.1


def test_sanctions_hurt_the_target(engine):
    base, pol = twins(engine, {"USA": {"policies": [{"block": "sanctions", "setting": 1, "target": "IRN"}]}})
    i = base.state.index["IRN"]
    assert pol.state["gdp_pc"][i] < 0.97 * base.state["gdp_pc"][i]


def test_war_and_its_end(engine):
    w = build_world(seed=6, params="central", engine=engine, keep_snapshots=False)
    w.submit("GRC", {"policies": [{"block": "declare_war", "target": "TUR"}]})
    w.run(1)
    i, j = w.state.index["GRC"], w.state.index["TUR"]
    assert w.state["interstate_war"][i, j] == 1 and w.state["interstate_war"][j, i] == 1
    w.submit("GRC", {"policies": [{"block": "ceasefire", "setting": 1, "target": "TUR"}]})
    w.submit("TUR", {"policies": [{"block": "ceasefire", "setting": 1, "target": "GRC"}]})
    w.run(1)
    assert w.state["interstate_war"][i, j] == 0
    kinds = [e.data.get("kind") for e in w.log.of_type("conflict")]
    assert "interstate_war_start" in kinds and "interstate_war_end" in kinds


def test_nuclear_strike_needs_weapons(engine):
    w = build_world(seed=6, params="central", engine=engine, keep_snapshots=False)
    w.submit("ITA", {"policies": [{"block": "nuclear_strike", "target": "FRA"}]})
    w.run(1)
    assert not [e for e in w.log.of_type("shock") if e.data.get("kind") == "nuclear_strike"]
    receipts = [e for e in w.log.of_type("warning") if e.country == "ITA"]
    assert receipts and "not available" in receipts[0].data["refused"][0]["reason"]


# ------------------------------------------------------------ interpreter ---

@pytest.fixture(scope="module")
def cat():
    return Catalogue.load()


COUNTRIES = ("FRA", "ITA", "EGY", "TUR")


def test_interpreter_fixes_what_it_safely_can(cat):
    plan = interpret({"policies": [{"block": "Carbon price", "setting": 500},
                                   {"block": "health", "setting": "2%"},
                                   {"block": "teleportation", "setting": 1},
                                   {"block": "sanctions", "setting": 1},
                                   {"block": "sanctions", "setting": 1, "target": "FRA"}]},
                     "FRA", cat, COUNTRIES)
    got = {(c.block, c.setting) for c in plan.changes}
    assert ("carbon_price", 300.0) in got and ("health", 2.0) in got
    reasons = " ".join(r["reason"] for r in plan.receipt.refused)
    assert "teleportation" in reasons and "needs a target" in reasons and "cannot target itself" in reasons


@pytest.mark.parametrize("text, block", [
    ("abolish the wealth tax", "wealth_tax"), ("no carbon tax", "carbon_price"), ("cancel elections", "elections"),
    ("cut income tax", "income_tax"), ("stop surveillance of citizens", "surveillance"),
    ("Introduce a carbon tax on all fuels", "carbon_price"),
])
def test_words_never_set_a_direction_or_a_size(cat, text, block):
    """The name of a policy inside a sentence says nothing about which way to move it: the interpreter points to
    the block and changes nothing."""
    plan = interpret({"ideas": [{"text": text, "strength": 1}]}, "ITA", cat, COUNTRIES)
    assert not plan.changes and not plan.ideas
    assert f"'{block}'" in plan.receipt.refused[0]["reason"]


@pytest.mark.parametrize("name", ["war", "carbon tax cut", "free press", "repeal carbon price", "tax cut"])
def test_a_policy_must_name_its_block_exactly(cat, name):
    """A loose name is not acted on, least of all for acts of war ('war' is an alias, 'War' the block's name
    as the briefing gives it, and only an exact id or name counts)."""
    loose = interpret({"policies": [{"block": name + " now", "setting": 1, "target": "ITA"}]}, "FRA", cat, COUNTRIES)
    assert not loose.changes and loose.receipt.refused
    exact = interpret({"policies": [{"block": "declare_war", "target": "ITA"}, {"block": "CARBON-PRICE", "setting": 5}]},
                      "FRA", cat, COUNTRIES)
    assert [(c.block, c.target) for c in exact.changes] == [("declare_war", "ITA"), ("carbon_price", None)]


def test_new_ideas_are_registered(cat):
    plan = interpret({"ideas": [{"text": "Citizens chosen by lot review every new law", "category": "institutions"}]},
                     "ITA", cat, COUNTRIES)
    assert not plan.changes and len(plan.ideas) == 1 and plan.ideas[0].category == "institutions"
    assert match_block("raise the minimum wage", cat)[0] == "minimum_wage"


def test_years_carry_the_label_of_the_data_they_match(engine):
    """The world is loaded with 2025; its first simulated year is 2026 and a century ends in 2125."""
    w = build_world(seed=1, params="central", engine=engine, keep_snapshots=False)
    loaded = float(w.state["population"].sum()) / 1e9
    assert w.year == 2026 and 8.15 < loaded < 8.26  # UN mid-2025: 8.23 billion, less the territories not simulated
    w.run(100)
    years = [e.year for e in w.log.of_type("indicator")]
    assert years[0] == 2026 and years[-1] == 2125
    assert 8.22 < w.log.of_type("indicator")[0].data["population_bn"] < 8.33  # UN mid-2026: 8.30 billion


def test_restating_a_policy_changes_nothing(engine):
    """A government that sends its whole programme every year gets the same world as one that sends it once.
    Before the fix every restatement restarted the policy's clock, and delayed effects never arrived."""
    turn = {"policies": [{"block": "education", "setting": 2}, {"block": "research", "setting": 2}],
            "ideas": [{"text": "Citizens chosen by lot review every new law", "category": "institutions"}]}

    def play(restate):
        w = build_world(seed=5, params="central", engine=engine, keep_snapshots=False)
        for year in range(12):
            if year == 0 or restate:
                w.submit("FRA", turn)
            w.step()
        return w

    once, often = play(False), play(True)
    assert once.checksum() == often.checksum()
    i = once.state.index["FRA"]
    assert once.state["channel:schooling"][i] > 0.1
    assert len(often.log.of_type("policy_change")) == 3


def test_no_war_empties_a_country(engine):
    """Deaths are capped as a share of the population, for the smallest country as for the largest."""
    w = build_world(seed=3, params="central", engine=engine, keep_snapshots=False)
    i = w.state.index["MCO"]
    before = float(w.state["population"][i])
    w.submit("MCO", {"policies": [{"block": "declare_war", "target": "MLT"}]})
    w.run(3)
    assert w.state["interstate_war"][i].sum() > 0 or [e for e in w.log.of_type("conflict")]
    assert float(w.state["population"][i]) > 0.9 * before
    assert float(w.state["conflict_death_rate"].max()) <= 1000.0  # 1% of the population, per 100,000


def test_new_ideas_are_neutral_and_replayable(cat):
    ref = reference_classes(cat)["institutions"]
    a = idea_effects(1, 12345, ref)
    assert a == idea_effects(1, 12345, ref)
    assert a != idea_effects(2, 12345, ref)
    draws = np.array([list(idea_effects(s, 777, ref).values()) for s in range(400)])
    # centred on zero: a new idea is presumed neither good nor bad
    assert abs(draws.mean()) < 0.1 * np.abs(draws).mean() * np.sqrt(draws.shape[1])


def test_turns_never_carry_text_into_the_world(engine):
    """Only the policy module sees turns; all other modules see numbers only."""
    for m in engine.modules:
        if m.name != "policy":
            assert not any("idea" in f or "statement" in f for f in m.reads)


def test_every_block_carries_costs_and_benefits(cat):
    """Neutral by construction: a block whose effects all point one way must say where the other side comes from."""
    silent = [b for b in cat.one_sided() if not cat[b].tradeoff]
    assert not silent, f"one-sided blocks without a tradeoff note: {silent}"


def test_ais_are_never_told_the_effects(cat):
    def keys(x):
        if isinstance(x, dict):
            return set(x) | set().union(*(keys(v) for v in x.values()))
        if isinstance(x, list):
            return set().union(*(keys(v) for v in x)) if x else set()
        return set()
    assert not keys(cat.briefing()) & {"effects", "effect", "channel", "low", "central", "high", "evidence", "grade"}


def test_sensitivity_finds_a_real_driver_and_ignores_noise():
    from world_engine.ensemble import first_order, noise_floor
    rng = np.random.default_rng(0)
    x, junk = rng.random(200), rng.random(200)
    y = 3 * x + rng.normal(0, 0.3, 200)
    floor = noise_floor(200)
    assert first_order(x, y) > 0.8 > floor
    assert first_order(junk, y) < floor
