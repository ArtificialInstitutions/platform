"""Bring finished shared-table matches into the open data (docs/specs/match-server.md, step 2).

Run every day by .github/workflows/tables-records.yml, which keeps <out> on the `open-data` branch:

    python3 engine/deploy/tables/collect.py --out data/server-records

It asks the table server for the matches finished since the last run (`/finished?since=`, the time kept in
<out>/.since), fetches each record (`/records/<id>`), checks that it replays exactly with the engine, cleans the
model server's address as the dataset does (`research/wargame/export.py`, clean_provider: only "local", "hosted" or
a public host name), and writes it as <out>/<match>.json. A record that does not replay is not kept, and is named.
The research session makes the dataset from this folder with export.py.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine" / "src"))
sys.path.insert(0, str(ROOT / "research" / "wargame"))
from export import clean_provider  # noqa: E402
from world_engine.wargame import replay  # noqa: E402

SERVER = "https://tables.artificialinstitutions.org"


def get(url: str) -> dict:
    # curl, not urllib: Cloudflare refuses Python's own user agent with 403
    out = subprocess.run(["curl", "-fsSL", "--max-time", "60", url], check=True, capture_output=True).stdout
    return json.loads(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--server", default=SERVER)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    mark = a.out / ".since"
    since = float(mark.read_text().strip()) if mark.exists() else 0.0
    finished = get(f"{a.server}/finished?since={since}")["finished"]
    kept, refused = 0, []
    for f in finished:
        mid = f["match"]
        rec = get(f"{a.server}/records/{mid}")
        if not replay(rec):
            refused.append(mid)
        else:
            for s in rec["seats"].values():
                s["provider"] = clean_provider(s.get("provider"))
            (a.out / f"{mid}.json").write_text(json.dumps(rec, ensure_ascii=False))
            kept += 1
        since = max(since, f["finished"])
    mark.write_text(f"{since}\n")
    print(f"{len(finished)} finished since the last run: {kept} kept"
          + (f", {len(refused)} did not replay and were left out: {', '.join(refused)}" if refused else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
