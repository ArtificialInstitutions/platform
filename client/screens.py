"""The design session's screens, filled with the player's own match.

The design session keeps its pages in `design/studies/`: the globe (`world-2`) and the paper set as a newspaper
(`pages-1`). Each is a page that reads one `data.js`, written from a match record by the study's own
`src/prepare.py`. The game does not copy those pages. It runs the study's own step on the record of a finished
match, keeps the `data.js` in the match's folder, and serves the page with that file in place of the study's sample.
So a change of the design session reaches the game with the next pull, and the look has one home.

    python3 client/screens.py globe|paper <match.json> <out folder>
"""
from __future__ import annotations

import json
import runpy
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "design" / "studies"
SCREENS = {"globe": STUDIES / "world-2", "paper": STUDIES / "pages-1"}
KINDS = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
         ".webp": "image/webp", ".mp4": "video/mp4", ".woff2": "font/woff2"}


def data(kind: str, folder: Path) -> Path | None:
    """The screen's data for the match in this folder, made once from its record. None when it cannot be made."""
    record, out = folder / "match.json", folder / f"screen-{kind}"
    if kind not in SCREENS or not record.exists() or not (SCREENS[kind] / "src" / "prepare.py").exists():
        return None
    made = out / "data.js"
    step = SCREENS[kind] / "src" / "prepare.py"
    if not made.exists() or made.stat().st_mtime < max(record.stat().st_mtime, step.stat().st_mtime):
        out.mkdir(exist_ok=True)
        done = subprocess.run([sys.executable, str(Path(__file__).resolve()), kind, str(record), str(out)],
                              cwd=ROOT, capture_output=True, text=True, timeout=120)
        if done.returncode or not made.exists():
            (out / "error.txt").write_text(done.stderr[-4000:])
            return None
    return made


def file(kind: str, name: str) -> Path | None:
    """A file of the screen's page. A film the page asks for may live in a neighbouring study."""
    home = SCREENS[kind].resolve()
    path = (home / name).resolve()
    if home not in path.parents or path.suffix not in KINDS:
        return None
    if path.exists():
        return path
    if path.parent.name == "films":      # the paper names films of the globe and of the acts between countries
        for other in sorted(STUDIES.glob("*/films")):
            if (other / path.name).exists():
                return other / path.name
        if path.name.startswith("btw_"):  # btw_war_declared.mp4 is relations-1's 11-war-declared.mp4
            for found in (STUDIES / "relations-1" / "films").glob("*-" + path.stem[4:].replace("_", "-") + ".mp4"):
                return found
    return None


def _globe(record: str, out: str) -> None:
    """The globe's own step draws its outlines from map files and a package the player's machine need not have.
    The outlines do not depend on the match, so they are taken from the study's sample."""
    geo, names = types.ModuleType("geo"), types.ModuleType("pycountry")
    geo.countries = lambda: []
    names.countries = None
    sys.modules["geo"], sys.modules["pycountry"] = geo, names
    home = SCREENS["globe"]
    sys.argv = ["prepare.py", record, out]
    runpy.run_path(str(home / "src" / "prepare.py"), run_name="__main__")
    made, head = Path(out) / "data.js", "window.MATCH = "
    mine = json.loads(made.read_text().removeprefix(head).rstrip().removesuffix(";"))
    sample = json.loads((home / "data.js").read_text().removeprefix(head).rstrip().removesuffix(";"))
    mine["shapes"] = sample["shapes"]
    mine["centre"] = {**sample["centre"], **{c: v for c, v in mine["centre"].items() if c not in sample["centre"]}}
    made.write_text(head + json.dumps(mine, separators=(",", ":"), ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    which, record, out = sys.argv[1:4]
    if which == "globe":
        _globe(record, out)
    else:
        sys.argv = ["prepare.py", record, out]
        runpy.run_path(str(SCREENS[which] / "src" / "prepare.py"), run_name="__main__")
