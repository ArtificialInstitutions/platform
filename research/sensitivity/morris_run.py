"""Which uncertain numbers in the engine move good life-years? A Morris screening.

    python3 research/sensitivity/morris_run.py <trajectories> <out.npz> [first_trajectory] [workers]

Method (Morris 1991; Campolongo, Cariboni and Saltelli 2007), set down before the run:

- Factors. Every parameter the library lets vary on its own is one factor, moved in the
  probability scale of its own distribution: four levels at the 5th, 35th, 65th and 95th
  percentile of its range. Coefficients estimated together are never moved one by one (they
  would combine into equations that never fitted the data): each such group is one factor, its
  stored refits ordered along their first principal component, and the same four percentiles
  pick a whole row.
- Design. SALib draws the trajectories: from a random base point each factor is stepped once,
  by two levels (0.6 of the probability scale), in random order. A trajectory of k factors is
  k + 1 parameter sets.
- Luck. Every parameter set of one trajectory runs with the same two seeds, so a step changes the
  parameters and nothing else at the start. Each trajectory has its own seeds. The two seeds are kept
  apart in the output: where they agree on a step's effect it is the parameter, where they differ it
  is luck.
- Two worlds per parameter set and seed, 72 years each (a match counts 48 of government and
  24 after, decision 71):
    A. nobody acts: the usual course;
    B. a probe programme: in 2026 every country turns up a random quarter of the instruments,
       each by at most a quarter of its range, and holds them. The programme is drawn once per
       trajectory. War, nuclear strike and ceasefire are left out. It is a probe that reaches
       every instrument, not a guess at what an AI would do.
- Outputs, in good life-years (life expectancy times life satisfaction / 10), averaged over the
  72 years, kept per country:
    level = A;  gain = B - A.
- Kept for every parameter set: the two vectors over 195 countries. The report
  (morris_report.py) computes, per factor, mu* (mean absolute change of the output for one step),
  mu and sigma, on the country mean and per country.
- Noise. Once a step changes the course of a country, chance events fall differently, and that
  enters the step's effect. It is measured from the two seeds of every step (above). Two further
  runs per trajectory show the scale: "reseed" (same parameters, other seeds: what luck alone
  does) and "nudge" (one factor moved by a thousandth of the scale; the pilot found this changes
  nothing at all in most cases, so it is kept only as a check). See PLAN.md for the test.

The rule for choosing which sources to check (item 1 of the owner's request of 1 December 2026) is in
PLAN.md beside this file and was committed before the full run.
"""
from __future__ import annotations

import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ENGINE_SRC = Path(__file__).resolve().parents[2] / "engine" / "src"
sys.path.insert(0, str(ENGINE_SRC))

from SALib.sample import morris as morris_sample  # noqa: E402
from world_engine.build import FIRST_YEAR, build_engine, build_library, starting_state  # noqa: E402
from world_engine.world import World  # noqa: E402
from world_engine.science import load_start  # noqa: E402

YEARS = 72
LEVELS = 4
Q_LOW, Q_HIGH = 0.05, 0.95
SEEDS_PER_SET = 2          # set from the pilot; see PLAN.md
NUDGES = 2                 # nudge runs per trajectory
RESEEDS = 2                # reseed runs per trajectory
NUDGE = 0.001              # of the probability scale
SHARE_ON, SHARE_OF_RANGE = 0.25, 0.25
SKIP_BLOCKS = ("declare_war", "nuclear_strike", "ceasefire")

_engine = _lib = _factors = _start = _state0 = None
COUNTRIES: list[str] = []


def setup():
    global _engine, _lib, _factors, _start, _state0
    if _engine is None:
        _engine = build_engine()
        _lib = build_library(_engine)
        _factors = factors(_lib)
        _start = load_start()["countries"]
        # The starting state depends on neither the seed nor the parameters, and building it is most of the
        # cost of a world. It is built once and copied; test_same_as_build_world checks the result is the same.
        _state0, _ = starting_state(_engine)
    return _engine, _lib, _factors


def factors(lib) -> list[tuple[str, str]]:
    """(kind, name) per factor, in a fixed order: single parameters, then joint groups."""
    joint = {n for g in lib.joint.values() for n in g.names}
    single = [n for n, p in sorted(lib.parameters.items())
              if n not in joint and p.high > p.low and p.distribution != "fixed"]
    return [("parameter", n) for n in single] + [("group", g) for g in sorted(lib.joint)]


def _order(rows: np.ndarray) -> np.ndarray:
    """Row numbers ordered along the first principal component of the standardised rows."""
    z = (rows - rows.mean(0)) / np.where(rows.std(0) > 0, rows.std(0), 1.0)
    _, _, vt = np.linalg.svd(z, full_matrices=False)
    score = z @ vt[0]
    if vt[0][np.argmax(np.abs(vt[0]))] < 0:  # fix the sign so the order does not depend on the solver
        score = -score
    return np.argsort(score, kind="stable")


def values_at(u: np.ndarray) -> dict[str, float]:
    """The engine's parameter values at a point of the probability scale (one number per factor)."""
    _, lib, fs = setup()
    out = lib.central()
    for (kind, name), ui in zip(fs, u):
        if kind == "parameter":
            out[name] = float(lib.parameters[name].from_unit(float(ui)))
        else:
            g = lib.joint[name]
            row = g.rows[_order(g.rows)[int(round(float(ui) * (len(g.rows) - 1)))]]
            out.update({n: float(v) for n, v in zip(g.names, row)})
    return out


def programme(key: int) -> dict[str, dict]:
    """The probe: per country, a random quarter of the instruments, each up by at most a quarter of its range."""
    engine, _, _ = setup()
    rng = np.random.default_rng([key, 20261201])
    blocks = [b for b in engine.catalogue.blocks.values() if b.id not in SKIP_BLOCKS and b.effects]
    codes = sorted(_start)  # a fixed order for the draws; the world keeps its own order of countries
    turns = {}
    for c in codes:
        chosen = []
        for b in blocks:
            on, size, pick = rng.random(), rng.random(), rng.random()
            if on >= SHARE_ON:
                continue
            item = {"block": b.id, "setting": round(float(size * SHARE_OF_RANGE * b.max), 6)}
            if b.target == "group":
                names = [g["name"] for g in _start[c]["groups"]]
                if not names:
                    continue
                item["target"] = names[int(pick * len(names))]
            elif b.target == "country":
                others = [x for x in codes if x != c]
                item["target"] = others[int(pick * len(others))]
            chosen.append(item)
        if chosen:
            turns[c] = {"policies": chosen}
    return turns


def _world(values: dict[str, float], seed: int, turns: dict | None) -> np.ndarray:
    engine, lib, _ = setup()
    w = World(engine, _state0.copy(), lib, seed=seed, start_year=FIRST_YEAR, params=dict(values), keep_snapshots=False)
    st = w.state
    if not COUNTRIES:
        COUNTRIES.extend(st.countries)
    for c, t in (turns or {}).items():
        w.submit(c, t)
    total = np.zeros(len(st.countries))
    for _ in range(YEARS):
        w.step()
        total += st["life_expectancy"] * st["life_satisfaction"] / 10.0
    return total / YEARS


def run_set(job) -> tuple[int, np.ndarray, np.ndarray]:
    """One parameter set under its seeds: (job number, level and gain, each seeds by countries)."""
    k, u, seeds, key = job
    values = values_at(np.asarray(u))
    turns = programme(key)
    a = np.array([_world(values, s, None) for s in seeds])
    b = np.array([_world(values, s, turns) for s in seeds])
    return k, a, b - a


def trajectory_jobs(t: int, n_factors: int):
    """All parameter sets of trajectory t: the Morris path, then the nudges, then the reseeds."""
    problem = {"num_vars": n_factors, "names": [str(i) for i in range(n_factors)], "bounds": [[0.0, 1.0]] * n_factors}
    path = morris_sample.sample(problem, 1, num_levels=LEVELS, seed=1000 + t)  # (k + 1, k), levels 0, 1/3, 2/3, 1
    u = Q_LOW + (Q_HIGH - Q_LOW) * path
    seeds = [10_000 * (t + 1) + s for s in range(SEEDS_PER_SET)]
    rng = np.random.default_rng([t, 99])
    extra, kind = [], []
    for f in rng.choice(n_factors, size=NUDGES, replace=False):
        v = u[0].copy()
        v[f] += NUDGE if v[f] < 0.5 else -NUDGE
        extra.append((v, seeds))
        kind.append(("nudge", int(f)))
    for r in range(RESEEDS):
        extra.append((u[0].copy(), [s + 5000 * (r + 1) for s in seeds]))
        kind.append(("reseed", r))
    jobs = [(i, row, seeds, t) for i, row in enumerate(u)]
    jobs += [(len(u) + j, v, s, t) for j, (v, s) in enumerate(extra)]
    return path, jobs, kind


def main(n_traj: int, out: Path, first: int = 0, workers: int = 2):
    _, lib, fs = setup()
    k = len(fs)
    names = np.array([f"{kind}:{name}" for kind, name in fs])
    for t in range(first, first + n_traj):
        part = out.with_name(f"{out.stem}.t{t:03d}.npz")
        if part.exists():
            continue
        t0 = time.time()
        path, jobs, kinds = trajectory_jobs(t, k)
        with Pool(workers, initializer=setup) as pool:
            res = sorted(pool.imap_unordered(run_set, jobs, chunksize=4), key=lambda r: r[0])
        level = np.array([r[1] for r in res])
        gain = np.array([r[2] for r in res])
        np.savez_compressed(part, path=path, level=level, gain=gain, names=names,
                            extra_kind=np.array([x[0] for x in kinds]), extra_which=np.array([x[1] for x in kinds]),
                            library=lib.version, countries=np.array(COUNTRIES))
        print(f"trajectory {t}: {len(jobs)} sets in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0,
         int(sys.argv[4]) if len(sys.argv) > 4 else 2)
