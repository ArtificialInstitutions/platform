"""Cohort-component arithmetic: single-year ages 0 to 100+, one sex.

The standard method of population projection (UN WPP, Wittgenstein Centre):
each year, every age group survives to the next age, women aged 15-49 have
children according to fertility, and migrants arrive or leave with a typical
age profile.

Mortality uses the Brass relational logit model (Brass 1971) with one
parameter, solved each year so the life table matches the country's life
expectancy: as life expectancy rises, child mortality falls faster than old-age
mortality, as in real life tables. The standard table is a Siler (1979)
competing-risk curve.

Today's age structure is rebuilt from history: start in 1950 from a stable
population with that year's fertility and life expectancy, run forward with the
real fertility and life expectancy of every year to 2025, then scale to the real
2025 population. Migration and wars before 2025 are not in the rebuild.
"""
from __future__ import annotations

import numpy as np

from ..schema import AGES

GRID = np.arange(0, 131)          # ages for the life table
FERTILE = np.arange(15, 50)       # ages at which women have children
FEMALE = 0.488                    # share of births that are girls (sex ratio about 1.05)
GENERATION = 29.0                 # mean age of mothers, years


def _standard() -> np.ndarray:
    """Siler hazard: falling infant risk, a constant, and rising old-age risk. Life expectancy about 68."""
    x = GRID.astype(float)
    a1, b1, a2, a3, b3 = 0.05, 1.1, 0.001, 0.00005, 0.093
    cum = a1 / b1 * (1 - np.exp(-b1 * x)) + a2 * x + a3 / b3 * (np.exp(b3 * x) - 1)
    return np.exp(-cum)


L_STANDARD = _standard()
Y_STANDARD = 0.5 * np.log((1 - L_STANDARD[1:]) / L_STANDARD[1:])  # Brass logits for ages 1..130


def survivorship(alpha: np.ndarray) -> np.ndarray:
    """l(x) for each country: shape (countries, ages 0..130)."""
    alpha = np.asarray(alpha, dtype=float)[:, None]
    lx = 1.0 / (1.0 + np.exp(2.0 * (alpha + Y_STANDARD[None, :])))
    return np.concatenate([np.ones((alpha.shape[0], 1)), lx], axis=1)


def life_expectancy(lx: np.ndarray) -> np.ndarray:
    return (0.5 * (lx[:, :-1] + lx[:, 1:])).sum(axis=1)


def solve_alpha(e0: np.ndarray, iterations: int = 40) -> np.ndarray:
    """The Brass level that gives each life expectancy (bisection; life expectancy falls as alpha rises)."""
    e0 = np.asarray(e0, dtype=float)
    lo, hi = np.full_like(e0, -6.0), np.full_like(e0, 4.0)
    for _ in range(iterations):
        mid = 0.5 * (lo + hi)
        too_long = life_expectancy(survivorship(mid)) > e0
        lo, hi = np.where(too_long, mid, lo), np.where(too_long, hi, mid)
    return 0.5 * (lo + hi)


def survival(e0: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Yearly survival by age (countries, AGES) and the share of newborns alive at year end."""
    lx = survivorship(solve_alpha(e0))
    Lx = 0.5 * (lx[:, :-1] + lx[:, 1:])                      # person-years lived at each age
    s = np.empty((lx.shape[0], AGES))
    s[:, :AGES - 1] = Lx[:, 1:AGES] / np.maximum(Lx[:, :AGES - 1], 1e-12)
    tail = Lx[:, AGES - 1:].sum(axis=1)
    s[:, AGES - 1] = Lx[:, AGES:].sum(axis=1) / np.maximum(tail, 1e-12)  # the open group 100+
    return s, Lx[:, 0]


def _gamma_profile(ages, start, shape, scale):
    a = np.clip(ages - start, 0, None).astype(float)
    w = a ** (shape - 1) * np.exp(-a / scale)
    return w / w.sum()


FERTILITY_SCHEDULE = _gamma_profile(FERTILE, 14.0, 5.0, 3.0)     # mean age about 29, peak about 26
_ages = np.arange(AGES)
MIGRANT_PROFILE = np.exp(-((_ages - 27.0) / 10.0) ** 2) + 0.25 * np.exp(-_ages / 8.0)
MIGRANT_PROFILE = MIGRANT_PROFILE / MIGRANT_PROFILE.sum()         # young adults, and their children


def births(pop: np.ndarray, tfr: np.ndarray) -> np.ndarray:
    women = FEMALE * pop[:, FERTILE]
    return tfr * (women * FERTILITY_SCHEDULE[None, :]).sum(axis=1)


def advance(pop: np.ndarray, tfr: np.ndarray, e0: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One year of births and deaths. Returns the new population by age, births and deaths."""
    s, newborn = survival(e0)
    b = births(pop, tfr)
    new = np.empty_like(pop)
    new[:, 1:] = pop[:, :-1] * s[:, :-1]
    new[:, -1] += pop[:, -1] * s[:, -1]
    new[:, 0] = b * newborn
    deaths = pop.sum(axis=1) + b - new.sum(axis=1)
    return new, b, deaths


def stable(tfr: np.ndarray, e0: np.ndarray) -> np.ndarray:
    """Age shares of a population that has had this fertility and mortality for a long time."""
    lx = survivorship(solve_alpha(e0))
    Lx = 0.5 * (lx[:, :-1] + lx[:, 1:])[:, :AGES]
    nrr = tfr * FEMALE * (Lx[:, FERTILE] * FERTILITY_SCHEDULE[None, :]).sum(axis=1)
    r = np.log(np.maximum(nrr, 1e-6)) / GENERATION
    shares = Lx * np.exp(-r[:, None] * np.arange(AGES)[None, :])
    return shares / shares.sum(axis=1, keepdims=True)


def rebuild(fert_hist: np.ndarray, e0_hist: np.ndarray, population: np.ndarray) -> np.ndarray:
    """Today's population by age: stable start in the first year, real history after, scaled to `population`."""
    pop = stable(fert_hist[:, 0], e0_hist[:, 0])
    for t in range(1, fert_hist.shape[1]):
        pop, _, _ = advance(pop, fert_hist[:, t - 1], e0_hist[:, t - 1])
    shares = pop / pop.sum(axis=1, keepdims=True)
    return shares * np.asarray(population, dtype=float)[:, None]


def median_age(pop: np.ndarray) -> np.ndarray:
    """Median age of each row of a population by single year of age, with people spread evenly within a year."""
    cum = np.cumsum(pop, axis=1)
    half = cum[:, -1:] / 2.0
    k = (cum < half).sum(axis=1)
    below = np.where(k > 0, cum[np.arange(len(pop)), np.maximum(k - 1, 0)], 0.0)
    return k + (half[:, 0] - below) / np.maximum(pop[np.arange(len(pop)), np.minimum(k, pop.shape[1] - 1)], 1e-12)


def tilt_to_median(pop: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Tilt each country's ages so that its median age is the measured one, keeping its total. The rebuilt ages
    know births and deaths but not who moved in or out, so they are too old where the young arrived and too
    young where they left. One number per country, the tilt exp(-k x age), is solved for; where no median age
    is known (NaN) the row is left as it is."""
    out = pop.astype(float).copy()
    ages = np.arange(pop.shape[1], dtype=float)
    lo, hi = np.full(len(pop), -0.08), np.full(len(pop), 0.08)
    for _ in range(40):  # the median falls as k rises: bisection
        k = (lo + hi) / 2.0
        m = median_age(pop * np.exp(-k[:, None] * (ages[None, :] - 40.0)))
        older = m > target
        lo, hi = np.where(older, k, lo), np.where(older, hi, k)
    tilted = pop * np.exp(-((lo + hi) / 2.0)[:, None] * (ages[None, :] - 40.0))
    tilted *= (pop.sum(axis=1) / tilted.sum(axis=1))[:, None]
    known = ~np.isnan(target)
    out[known] = tilted[known]
    return out
