"""The science library: parameters estimated offline in science/, read by the modules.

The file is produced by science/estimate/run_all.py and never edited by hand.
"""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

from .params import Grade, JointGroup, Parameter

LIBRARY_DIR = Path(__file__).resolve().parent / "library"
DEFAULT = "science-0.2"


class Science:
    def __init__(self, data: dict, digest: str = ""):
        self.version: str = data["version"]
        self.digest = digest  # fingerprint of the file's content: a regenerated library is a different library
        self.params: dict[str, Parameter] = {}
        for raw in data["parameters"]:
            lo, c, hi = float(raw["low"]), float(raw["central"]), float(raw["high"])
            lo, hi = min(lo, c), max(hi, c)  # a bootstrap range can miss a skewed point estimate; keep it inside
            self.params[raw["name"]] = Parameter(raw["name"], raw["unit"], lo, c, hi, Grade(raw["grade"]),
                                                 raw["evidence"], raw.get("description", ""))
        self.joint = {name: JointGroup(name, tuple(g["names"]), np.asarray(g["draws"], dtype=float))
                      for name, g in data.get("joint", {}).items()}
        self.tables: dict = data.get("tables", {})

    def __getitem__(self, name: str) -> Parameter:
        return self.params[name]

    def prefixed(self, prefix: str) -> list[Parameter]:
        return [p for n, p in self.params.items() if n.startswith(prefix)]

    def joint_for(self, names) -> list[JointGroup]:
        names = set(names)
        return [g for g in self.joint.values() if set(g.names) <= names]


@lru_cache(maxsize=4)
def load_science(version: str = DEFAULT) -> Science:
    data = (LIBRARY_DIR / f"{version}.json").read_bytes()
    return Science(json.loads(data), hashlib.sha256(data).hexdigest()[:12])


@lru_cache(maxsize=4)
def load_start(version: str = "start-2025") -> dict:
    return json.loads((LIBRARY_DIR / f"{version}.json").read_text())
