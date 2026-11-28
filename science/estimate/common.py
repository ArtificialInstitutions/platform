"""Shared tools: loading the panel, bootstrapping by country, recording results."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SCIENCE = HERE.parent
PANEL = SCIENCE / "data" / "panel.csv"
WORLD = SCIENCE / "data" / "world.csv"


def panel() -> pd.DataFrame:
    return pd.read_csv(PANEL)


def world() -> pd.DataFrame:
    return pd.read_csv(WORLD)


def logit(x, eps=0.005):
    x = np.clip(x, eps, 1 - eps)
    return np.log(x / (1 - x))


def ols(y: np.ndarray, X: np.ndarray) -> np.ndarray:
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def cluster_bootstrap(df: pd.DataFrame, fit, n: int = 300, seed: int = 0, cluster: str = "code") -> np.ndarray:
    """Re-estimate `fit(df) -> 1-D array` on samples that redraw whole countries with replacement.
    Resampling countries, not rows, keeps each country's history together, so the
    ranges reflect how much the answer depends on which countries happen to be in the data."""
    rng = np.random.default_rng(seed)
    groups = {k: g for k, g in df.groupby(cluster)}
    keys = np.array(list(groups))
    out = []
    for _ in range(n):
        pick = rng.choice(keys, size=len(keys), replace=True)
        sample = pd.concat([groups[k] for k in pick], ignore_index=True)
        try:
            out.append(fit(sample))
        except (np.linalg.LinAlgError, ValueError):
            continue
    return np.array(out)


@dataclass
class Estimate:
    """One parameter as it goes into the engine's parameter library."""
    name: str
    unit: str
    central: float
    low: float
    high: float
    grade: str
    evidence: str
    description: str

    @classmethod
    def from_draws(cls, name, unit, central, draws, grade, evidence, description, q=(2.5, 97.5)):
        lo, hi = np.percentile(draws, q)
        lo, hi = min(lo, central), max(hi, central)
        return cls(name, unit, float(central), float(lo), float(hi), grade, evidence, description)


@dataclass
class Report:
    title: str
    lines: list[str] = field(default_factory=list)

    def add(self, *lines: str) -> None:
        self.lines.extend(lines)

    def markdown(self) -> str:
        return "\n".join([f"## {self.title}", "", *self.lines, ""])


def joint(names, draws, max_rows: int = 300) -> dict:
    """Parameters estimated together, as rows of jointly drawn values.

    Coefficients of one equation are correlated (a higher constant goes with a lower slope), so a world
    must draw them together, as one row, not one by one from their separate ranges.
    """
    d = np.asarray(draws, dtype=float)[:max_rows]
    assert d.shape[1] == len(names)
    return {"names": list(names), "draws": np.round(d, 6).tolist()}


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, default=lambda o: asdict(o)))
