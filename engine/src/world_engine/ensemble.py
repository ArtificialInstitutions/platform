"""Ensembles: many possible worlds, to see what holds across the uncertainty.

One match is one world: one draw of every contested parameter and one run of
luck. A research question ("does a carbon price cut warming by 2100? by how
much?") is answered across many worlds:

- Parameter sets cover every range evenly (Latin hypercube; McKay, Beckman and
  Conover 1979), with jointly estimated coefficients drawn as whole rows.
- Policy experiments use twin worlds: the same parameters and the same seed,
  with and without the policy (common random numbers), so the difference is the
  policy's effect in that world, not luck.
- Sensitivity: which uncertain parameters drive an outcome, by first-order
  variance shares estimated from the ensemble itself (the given-data estimator
  of Plischke, Borgonovo and Smith 2013), and by rank correlation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

import numpy as np

from .build import build_engine, build_library, build_world
from .engine import Engine

Turns = Callable[[int, "object"], None]  # (year, world) -> submit turns for that year


@dataclass
class Ensemble:
    params: list[dict[str, float]]
    seeds: list[int]
    years: list[int]
    indicators: dict[str, np.ndarray] = field(default_factory=dict)  # name -> (worlds, years)
    finals: list[dict[str, float]] = field(default_factory=list)      # extra end-of-run outcomes per world
    watched: list[dict[int, object]] = field(default_factory=list)    # per world: year -> what `watch` returned

    def fan(self, name: str, q=(5, 25, 50, 75, 95)) -> dict[int, list[float]]:
        a = self.indicators[name]
        return {y: [float(np.percentile(a[:, k], qq)) for qq in q] for k, y in enumerate(self.years)}

    def at(self, name: str, year: int) -> np.ndarray:
        return self.indicators[name][:, self.years.index(year)]


def run(n: int, years: int = 100, seed: int = 0, turns: Turns | None = None, engine: Engine | None = None,
        params: Sequence[Mapping[str, float]] | None = None, finals: Callable | None = None,
        watch: Callable | None = None) -> Ensemble:
    """watch(year, world), called after each simulated year, returns what to keep for that year, or None."""
    engine = engine or build_engine()
    lib = build_library(engine)
    sets = [dict(p) for p in params] if params is not None else lib.latin_hypercube(n, np.random.default_rng(seed))
    seeds = [seed * 100_000 + k for k in range(len(sets))]
    series: dict[str, list[list[float]]] = {}
    out_finals, out_watched = [], []
    yrs: list[int] = []
    for p, s in zip(sets, seeds):
        w = build_world(seed=s, params=p, engine=engine, keep_snapshots=False)
        seen: dict[int, object] = {}
        for _ in range(years):
            if turns is not None:
                turns(w.year, w)
            year = w.year
            w.step()
            if watch is not None and (got := watch(year, w)) is not None:
                seen[year] = got
        out_watched.append(seen)
        ind = w.log.of_type("indicator")
        yrs = [e.year for e in ind]
        for key in ind[0].data:
            series.setdefault(key, []).append([float(e.data[key]) for e in ind])
        out_finals.append(finals(w) if finals else {})
    return Ensemble(sets, seeds, yrs, {k: np.asarray(v) for k, v in series.items()}, out_finals, out_watched)


def first_order(x: np.ndarray, y: np.ndarray, bins: int | None = None) -> float:
    """Share of the variance of y explained by x alone: Var(E[y | x]) / Var(y), from the sample itself."""
    n = len(y)
    if n < 8 or np.var(y) == 0:
        return 0.0
    bins = bins or max(2, int(round(n ** (1 / 3))))
    order = np.argsort(x, kind="stable")
    groups = np.array_split(y[order], bins)
    means = np.array([g.mean() for g in groups])
    sizes = np.array([len(g) for g in groups])
    s = float(np.sum(sizes * (means - y.mean()) ** 2) / n / np.var(y))
    return max(0.0, s - (bins - 1) / (n - 1))  # remove the share expected from noise alone


def noise_floor(n: int, reps: int = 2000, q: float = 99.0, seed: int = 0) -> float:
    """The variance share a parameter with no effect at all reaches by chance in an ensemble of n worlds.

    The estimator depends only on the ranks of the parameter, so one null distribution serves every parameter.
    With about 200 parameters, the 99th percentile keeps false alarms to about two per outcome."""
    rng = np.random.default_rng(seed)
    x = np.arange(n, dtype=float)
    return float(np.percentile([first_order(x, rng.permutation(n).astype(float)) for _ in range(reps)], q))


def sensitivity(ens: Ensemble, y: np.ndarray, top: int = 10) -> list[tuple[str, float, float]]:
    """(parameter, first-order variance share, Spearman correlation) for parameters above the noise floor,
    most important first."""
    from scipy.stats import spearmanr
    floor = noise_floor(len(y))
    names = sorted(ens.params[0])
    rows = []
    for name in names:
        x = np.array([p[name] for p in ens.params])
        if np.ptp(x) == 0:
            continue
        s = first_order(x, y)
        if s <= floor:
            continue
        rho = spearmanr(x, y).statistic
        rows.append((name, s, float(rho) if np.isfinite(rho) else 0.0))
    rows.sort(key=lambda r: -r[1])
    return rows[:top]


def twin_effect(n: int, policy: Turns, years: int = 100, seed: int = 0, engine: Engine | None = None,
                watch: Callable | None = None):
    """The same n worlds with and without a policy. Returns (without, with); `watch` applies to both."""
    engine = engine or build_engine()
    lib = build_library(engine)
    sets = lib.latin_hypercube(n, np.random.default_rng(seed))
    base = run(n, years, seed, None, engine, sets, watch=watch)
    treated = run(n, years, seed, policy, engine, sets, watch=watch)
    return base, treated
