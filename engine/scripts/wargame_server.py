"""Run the wargame match server (spec docs/specs/wargame.md).

    python3 engine/scripts/wargame_server.py --port 8765 --records records/wargame --deadline 60
Then: create a match (POST /matches), seat players with client/wargame_seat.py, start it (POST /matches/<id>/start),
and watch the record grow at /matches/<id>/record.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from world_engine.wargame.server import DEADLINE, serve  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--host", default="127.0.0.1")
ap.add_argument("--port", type=int, default=8765)
ap.add_argument("--records", default="wargame-records")
ap.add_argument("--deadline", type=float, default=DEADLINE,
                help="seconds a day at the start; it grows to 1.5 x the slowest answer, up to 300 (or this, if higher)")
a = ap.parse_args()
httpd = serve(a.host, a.port, Path(a.records), a.deadline)
print(f"Wargame server on http://{a.host}:{a.port}, records in {a.records}/, {a.deadline:.0f} s a day")
httpd.serve_forever()
