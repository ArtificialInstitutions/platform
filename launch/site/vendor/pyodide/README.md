# Python in the browser: Pyodide and numpy

The play page (`launch/site/play/`, decision 2026-12-11-play-in-the-browser) runs the wargame's own Python engine in the player's browser. These files are that Python, served from our own site at `/play/pyodide/` so that the page loads nothing from anyone else. `build.mjs` copies them; this README stays out of the site.

| File | What it is | Source | Licence |
| --- | --- | --- | --- |
| `pyodide.mjs`, `pyodide.asm.mjs`, `pyodide.asm.wasm` | Pyodide 314.0.8: CPython 3.14.2 compiled to WebAssembly, and its loader | `pyodide-core-314.0.8.tar.bz2`, https://github.com/pyodide/pyodide/releases/tag/314.0.8 | Mozilla Public License 2.0 (Pyodide); the Python Software Foundation License (CPython inside it) |
| `python_stdlib.zip` | Python's standard library, as Pyodide ships it | the same archive | Python Software Foundation License |
| `numpy-2.4.6-cp314-cp314-pyemscripten_2026_0_wasm32.whl` | numpy 2.4.6 built for Pyodide (the match's dice need it, `world_engine/rng.py`) | `pyodide-314.0.8.tar.bz2`, the same release page | BSD 3-Clause (numpy) |
| `pyodide-lock.json` | Pyodide's package list, cut to numpy alone | made from the release's `pyodide-lock.json` (numpy's entry and its sha256 unchanged) | as Pyodide |

The files are unchanged copies. Licence texts: https://www.mozilla.org/en-US/MPL/2.0/ , https://docs.python.org/3/license.html , https://numpy.org/doc/stable/license.html .

To update: take the same files from a newer release (the core archive, and numpy's wheel from the full archive), cut its `pyodide-lock.json` to numpy's entry, change the version here, and play a match on the play page. The engine needs only numpy.
