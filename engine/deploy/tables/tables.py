"""The public shared table: the wargame match server as it runs on the rented server (docs/specs/match-server.md).

Started by the system service `tables` (cloud-config.yaml). It listens only on this machine; the Cloudflare Tunnel
brings https://tables.artificialinstitutions.org to it. The engine's files sit beside this one, as the update
check (update.py) took them from the site.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world_engine.wargame.server import DEADLINE, serve  # noqa: E402

PORT = int(os.environ.get("TABLES_PORT", "8765"))
RECORDS = Path(os.environ.get("TABLES_RECORDS", "/var/lib/tables/records"))

if __name__ == "__main__":
    httpd = serve("127.0.0.1", PORT, RECORDS, DEADLINE, venue="server", public=True)
    print(f"Shared tables on 127.0.0.1:{PORT}, records in {RECORDS}", flush=True)
    httpd.serve_forever()
