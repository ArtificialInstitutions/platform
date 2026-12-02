#!/usr/bin/env bash
# Download the raw sources the science layer estimates from. Run from the science folder.
set -euo pipefail
mkdir -p raw
curl -fL -o raw/vdem.RData https://raw.githubusercontent.com/vdeminstitute/vdemdata/master/data/vdem.RData
curl -fL -o raw/owid-co2-data.csv https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv
curl -fL -o raw/owid-energy-data.csv https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv
curl -fL -o raw/vparty.RData https://raw.githubusercontent.com/vdeminstitute/vdemdata/master/data/vparty.RData
curl -fL -o raw/parlgov-partyfacts.csv https://raw.githubusercontent.com/hdigital/partyfactsdata/main/import/parlgov/parlgov.csv
echo "Done. Next: python3 build_panel.py && python3 estimate/run_all.py"
