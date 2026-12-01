"""Draw the ten constitutions for the first test of the coding sheet.

    python3 research/coding/test-1/draw.py <folder of texts>

The frame is every text in the folder that is a constitution in force (three historic texts are left out by
name) and no longer than 60,000 words (a coder must be able to read it whole). Ten are drawn without
replacement from the sorted frame with a seed fixed here. Prints the draw and a fingerprint of every text.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20261201
HISTORIC = {"Baden_1818", "Bavaria_1808", "Germany_Prussia_1919"}
MAX_WORDS = 60_000

folder = Path(sys.argv[1])
words = {p.stem: len(p.read_text(encoding="utf-8").split()) for p in sorted(folder.glob("*.txt"))}
frame = sorted(k for k, n in words.items() if k not in HISTORIC and n <= MAX_WORDS)
draw = sorted(np.random.default_rng(SEED).choice(frame, size=10, replace=False).tolist())
out = {"seed": SEED, "texts_in_folder": len(words), "left_out_historic": sorted(HISTORIC & set(words)),
       "left_out_too_long": sorted(k for k, n in words.items() if n > MAX_WORDS and k not in HISTORIC),
       "frame": len(frame),
       "draw": [{"id": k, "words": words[k],
                 "sha256": hashlib.sha256((folder / f"{k}.txt").read_bytes()).hexdigest()} for k in draw]}
print(json.dumps(out, indent=1))
