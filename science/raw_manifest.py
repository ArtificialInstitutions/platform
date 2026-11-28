"""Fingerprints of the raw inputs, so estimates can be traced to the exact files they were made from.

    python3 raw_manifest.py          check raw/ against raw.sha256
    python3 raw_manifest.py --write  record the files now in raw/

The raw files are too large and too restricted to commit, and two of the download links in fetch_raw.sh follow
their source's latest version: without fingerprints, a re-run a year from now would quietly estimate from
different data. The build scripts stop when a file differs from the record.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

RAW = Path(__file__).resolve().parent / "raw"
MANIFEST = Path(__file__).resolve().parent / "raw.sha256"
SKIP = {"wpp_annex.txt", "ged261-csv.zip"}  # derived or duplicate files


def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def current() -> dict[str, str]:
    files = sorted(p for p in RAW.rglob("*") if p.is_file() and p.name not in SKIP and not p.name.startswith("."))
    return {p.relative_to(RAW).as_posix(): fingerprint(p) for p in files}


def recorded() -> dict[str, str]:
    lines = [ln.split("  ", 1) for ln in MANIFEST.read_text().splitlines() if ln and not ln.startswith("#")]
    return {name: digest for digest, name in lines}


def check(names: list[str] | None = None) -> None:
    """Stop if a raw file that is present differs from the record. Missing files are the caller's business."""
    want = recorded()
    for name in names or want:
        path = RAW / name
        if path.exists() and name in want and fingerprint(path) != want[name]:
            raise SystemExit(f"raw/{name} is not the file the estimates were made from (see science/raw.sha256). "
                             "If the new version is intended, run raw_manifest.py --write and say so in the pull request.")


if __name__ == "__main__":
    if "--write" in sys.argv:
        MANIFEST.write_text("# SHA-256 of every raw input, written by raw_manifest.py --write\n"
                            + "".join(f"{d}  {n}\n" for n, d in current().items()))
        print(f"recorded {len(current())} files")
    else:
        check()
        have, want = current(), recorded()
        print(f"{len(set(have) & set(want))} of {len(want)} recorded files present and unchanged; "
              f"not recorded: {sorted(set(have) - set(want)) or 'none'}")
