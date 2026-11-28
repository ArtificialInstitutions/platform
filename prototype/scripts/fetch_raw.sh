#!/usr/bin/env bash
# Download the two large raw files that are not stored in the repository.
# Run from the prototype folder: bash scripts/fetch_raw.sh
set -euo pipefail
mkdir -p data/raw/github
curl -fL -o data/raw/github/owid-co2-data.csv \
  https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv
curl -fL -o data/raw/github/owid-energy-data.csv \
  https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv
echo "Done. Rebuild with: python3 scripts/build_dataset.py . && python3 scripts/prep_sim_data.py ."
