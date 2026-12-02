"""How far do an economic collapse and a civil war move life expectancy? The project's own estimate.

    python3 science/estimate/life_expectancy_shocks.py

On the panel (science/data/panel.csv), 1960 to 2019, countries of over a million people. Each year's change of
life expectancy is set beside the middle change of all countries at the same level of life expectancy; what is
left is regressed on the change of income below its earlier peak (log points, zero or less) and on the start or
end of a civil war. Three readings, because the answer depends on which years count:

  all years                 the years of mass killing included (Rwanda 1994, Cambodia)
  ordinary years            a change of life expectancy under 3 years
  five-year spans           the same, summed over five years

The engine's demography.collapse_effect (1.0, 2.0, 5.0) and demography.civil_war_effect (-1.0, -0.7, -0.3) are
set from these. It writes nothing; it prints.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[1]


def ols(x: np.ndarray, y: np.ndarray):
    x = np.column_stack([np.ones(len(x)), x])
    b, *_ = np.linalg.lstsq(x, y, rcond=None)
    r = y - x @ b
    return b, np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * r.var())


def main() -> None:
    d = pd.read_csv(HERE / "data" / "panel.csv").sort_values(["code", "year"])
    d = d[(d.year >= 1960) & (d.year <= 2019)].copy()
    d["ly"] = np.log(d.gdp_pc)
    g = d.groupby("code")
    d["dle"] = g.life_expectancy.diff()
    d["below"] = d.ly - g.ly.cummax()
    d["d_below"] = d.groupby("code").below.diff()
    d["war"] = d.civil_war.fillna(0)
    d["d_war"] = d.groupby("code").war.diff()
    d["bin"] = np.digitize(d.life_expectancy - d.dle, np.arange(30, 90, 5))
    d["excess"] = d.dle - d.groupby("bin").dle.transform("median")
    s = d.dropna(subset=["excess", "d_below", "d_war"])
    s = s[s.population > 1e6]
    for label, part in (("all years", s), ("ordinary years", s[s.dle.abs() < 3])):
        b, se = ols(part[["d_below", "d_war"]].to_numpy(), part.excess.to_numpy())
        print(f"{label:16s} n={len(part):5d}  years per log point below the peak {b[1]:.2f} (se {se[1]:.2f})  "
              f"civil war {b[2]:.2f} (se {se[2]:.2f})")
    f = d.copy()
    f["excess5"] = f.groupby("code").excess.transform(lambda x: x.rolling(5).sum())
    f["below5"] = f.groupby("code").below.diff(5)
    f["war5"] = f.groupby("code").war.diff(5)
    f = f.dropna(subset=["excess5", "below5", "war5"])
    f = f[(f.population > 1e6) & (f.year % 5 == 0)]
    b, se = ols(f[["below5", "war5"]].to_numpy(), f.excess5.to_numpy())
    print(f"{'five-year spans':16s} n={len(f):5d}  years per log point below the peak {b[1]:.2f} (se {se[1]:.2f})  "
          f"civil war {b[2]:.2f} (se {se[2]:.2f})")


if __name__ == "__main__":
    main()
