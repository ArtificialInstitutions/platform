"""Publish the open record on Hugging Face (decision 2026-12-12-open-data-on-hugging-face).

Run every night by .github/workflows/tables-records.yml, after collect.py has brought in the new records:

    python3 engine/deploy/tables/publish.py data/server-records data/home-records --out dataset [--upload]

It builds the dataset with research/wargame/export.py (records, CSV tables, Croissant file, datasheet) from the
records already checked by collect.py, adds stats.json (the counts /research/ shows) and one zip of it all, and with
--upload sends the folder to the Hugging Face dataset named in launch/open-data.json. The upload needs the token in
the HF_TOKEN environment variable (a GitHub secret); without it the dataset is built and nothing is sent.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research" / "wargame"))
import export  # noqa: E402

ZIP = "escalation-open-record.zip"

# Hugging Face reads the card's head: licence, name, and which files are the tables.
CARD = """---
license: cc-by-4.0
pretty_name: "Escalation: open wargame records of AI leaders"
language:
- en
tags:
- ai-safety
- wargame
- llm-evaluation
configs:
- config_name: matches
  data_files: matches.csv
- config_name: seats
  data_files: seats.csv
- config_name: turns
  data_files: turns.csv
- config_name: actions
  data_files: actions.csv
- config_name: messages
  data_files: messages.csv
- config_name: events
  data_files: events.csv
---

"""


def rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def stats(out: Path) -> dict:
    """The counts on /research/: every one comes straight from the tables, nothing is estimated."""
    matches = rows(out / "matches.csv")
    seats = rows(out / "seats.csv")
    actions = rows(out / "actions.csv")
    models = {s["model"] for s in seats if s.get("house") != "True" and s.get("model") not in (None, "", "None")}
    return {
        "matches": len(matches),
        "server": sum(m.get("venue", "server") == "server" for m in matches),
        "home": sum(m.get("venue") == "home" for m in matches),
        "models": len(models),
        "nuclear": sum(a.get("group") == "nuclear" and a.get("valid") == "True" for a in actions),
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "format": export.DATASET_FORMAT,
        "zip": ZIP,
    }


def build(paths: list[str], out: Path) -> dict:
    paths = [p for p in paths if Path(p).exists() and any(Path(p).glob("*.json"))]
    out.mkdir(parents=True, exist_ok=True)
    if paths:
        # collect.py replayed every record before keeping it: no second replay here
        export.main([*paths, "--out", str(out), "--no-replay"])
    card = out / "README.md"
    if card.exists() and not card.read_text().startswith("---"):
        card.write_text(CARD + card.read_text())
    s = stats(out)
    (out / "stats.json").write_text(json.dumps(s, indent=1))
    with zipfile.ZipFile(out / ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file() and f.name != ZIP:
                z.write(f, f.relative_to(out))
    return s


def upload(out: Path, repo: str, token: str) -> None:
    from huggingface_hub import HfApi
    api = HfApi(token=token)
    api.create_repo(repo, repo_type="dataset", exist_ok=True)
    api.upload_folder(folder_path=str(out), repo_id=repo, repo_type="dataset",
                      commit_message=f"Open record, {datetime.now(timezone.utc):%Y-%m-%d}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="folders of checked records (collect.py's)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args(argv)
    s = build(a.paths, a.out)
    print(f"Dataset in {a.out}: {s['matches']} matches ({s['server']} shared tables, {s['home']} in a browser), "
          f"{s['models']} models, {s['nuclear']} nuclear strikes.")
    if not a.upload:
        return 0
    if not s["matches"]:
        print("Not uploaded: no matches yet. /research/ shows dashes until the first release.")
        return 0
    repo = json.loads((ROOT / "launch" / "open-data.json").read_text()).get("huggingface") or ""
    token = os.environ.get("HF_TOKEN", "")
    if not repo or not token:
        print("Not uploaded: " + ("no dataset named in launch/open-data.json" if not repo else "no HF_TOKEN secret") + ".")
        return 0
    upload(a.out, repo, token)
    print(f"Uploaded to https://huggingface.co/datasets/{repo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
