"""Small helpers shared by the science modules."""
from __future__ import annotations

import numpy as np

from ..params import Grade, Parameter

LOGIT_EPS = 0.005  # as in science/estimate/common.py


def logit(x):
    x = np.clip(x, LOGIT_EPS, 1 - LOGIT_EPS)
    return np.log(x / (1 - x))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def design(name, unit, low, central, high, reason, description="", grade=Grade.DESIGN) -> Parameter:
    """A parameter that is a design choice, or rests on literature not yet in the science layer."""
    return Parameter(name, unit, low, central, high, grade, reason, description)


def binned(values, edges, table):
    """Look a value up in a table defined on bins with the given edges (values outside use the end bins)."""
    i = np.clip(np.digitize(values, edges) - 1, 0, len(table) - 1)
    return np.asarray(table)[i]
