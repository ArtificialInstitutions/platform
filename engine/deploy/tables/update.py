"""The update check of the rented server (docs/specs/match-server.md, "Updates").

Every 10 minutes (the `tables-update` timer): fetch the server's files from the site, where every merge to main
publishes them (`/tables/server.json`, made by launch/site/build.mjs). If they changed, write them beside this
file and restart the server, but only when no table is running or waiting for players. No key and no login:
the files are the same public files the site already serves to browsers.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

SITE = os.environ.get("TABLES_SITE", "https://artificialinstitutions.org/tables/server.json")
APP = Path(__file__).resolve().parent
HEALTH = "http://127.0.0.1:8765/health"


def busy() -> bool:
    try:
        with urllib.request.urlopen(HEALTH, timeout=5) as r:
            h = json.loads(r.read())
        return bool(h.get("running") or h.get("open"))
    except OSError:
        return False                       # not answering: nothing to protect


def main(first: bool = False) -> int:
    # curl, not urllib: Cloudflare refuses Python's own user agent with 403 (12 December 2026)
    data = subprocess.run(["curl", "-fsSL", "--max-time", "60", SITE], check=True, capture_output=True).stdout
    version = hashlib.sha256(data).hexdigest()
    mark = APP / ".version"
    if mark.exists() and mark.read_text().strip() == version:
        return 0
    if not first and busy():
        print("new version waiting: a table is open or running", flush=True)
        return 0
    bundle = json.loads(data)
    for path, text in bundle["files"].items():
        if path.startswith("/") or ".." in Path(path).parts:
            raise SystemExit(f"refused path {path}")
        f = APP / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    mark.write_text(version)
    print(f"installed {bundle.get('engine')} ({version[:12]})", flush=True)
    if not first:
        subprocess.run(["systemctl", "restart", "tables"], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(first="--first" in sys.argv))
