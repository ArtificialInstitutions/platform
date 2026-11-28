"""Write the data coverage report for a region: python scripts/coverage_report.py [region]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from world_engine.data import REPO_ROOT, coverage_markdown, load_starting_state  # noqa: E402
from world_engine.regions import REGIONS  # noqa: E402

region = sys.argv[1] if len(sys.argv) > 1 else "mediterranean"
state, prov = load_starting_state()
md = coverage_markdown(state, prov, REGIONS[region], f"Starting data: {region.title()}")
out = REPO_ROOT / "docs" / "data" / f"{region}-coverage.md"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(md)
print(f"wrote {out.relative_to(REPO_ROOT)}")
