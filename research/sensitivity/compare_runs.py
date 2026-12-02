"""Two screenings set side by side: the same trajectories run on two versions of the engine.

    python3 research/sensitivity/compare_runs.py <factors.csv before> <factors.csv after> <out.json>

Both tables come from morris_report.py on the same trajectory numbers, so the starting points, the steps and the
seeds are the same and only the engine differs.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from scipy.stats import spearmanr


def load(path):
    return {r["factor"]: r for r in csv.DictReader(open(path))}


def ranked(rows, o):
    m = sorted((r for r in rows.values() if r[f"{o}_status"] == "matters"), key=lambda r: -float(r[f"{o}_mustar"]))
    return [r["factor"] for r in m]


if __name__ == "__main__":
    a, b = load(sys.argv[1]), load(sys.argv[2])
    out = {}
    for o in ("gain", "level"):
        ra, rb = ranked(a, o), ranked(b, o)
        both = sorted(set(a) & set(b))
        rho = spearmanr([float(a[f][f"{o}_mustar"]) for f in both], [float(b[f][f"{o}_mustar"]) for f in both])[0]
        out[o] = {
            "matter_before": len(ra), "matter_after": len(rb),
            "top_ten_before": [f.split(":", 1)[1] for f in ra[:10]], "top_ten_after": [f.split(":", 1)[1] for f in rb[:10]],
            "top_ten_in_both": len(set(ra[:10]) & set(rb[:10])),
            "rank_correlation_of_size_all_factors": round(float(rho), 3),
            "summed_size_before": round(sum(float(r[f"{o}_mustar"]) for r in a.values()), 3),
            "summed_size_after": round(sum(float(r[f"{o}_mustar"]) for r in b.values()), 3),
            "changed_most": sorted(
                ({"factor": f.split(":", 1)[1], "before": round(float(a[f][f"{o}_mustar"]), 4),
                  "after": round(float(b[f][f"{o}_mustar"]), 4),
                  "rank_before": ra.index(f) + 1 if f in ra else None, "rank_after": rb.index(f) + 1 if f in rb else None}
                 for f in both), key=lambda d: -abs(d["after"] - d["before"]))[:8]}
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
