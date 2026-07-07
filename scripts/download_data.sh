#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR"

echo "=== Downloading Real Datasets ==="

mkdir -p data/raw

COVID_URL="https://covid.ourworldindata.org/data/owid-covid-data.csv"
COVID_DEST="data/raw/owid-covid-data.csv"

if [ -f "$COVID_DEST" ] && [ "$(stat -c%s "$COVID_DEST" 2>/dev/null)" -gt 100000 ]; then
    echo "[SKIP] COVID data already exists: $COVID_DEST ($(du -h "$COVID_DEST" | cut -f1))"
else
    echo "[DOWNLOAD] COVID-19 data from Our World in Data..."
    curl -L "$COVID_URL" -o "$COVID_DEST"
    echo "[OK] Saved: $COVID_DEST ($(du -h "$COVID_DEST" | cut -f1))"
fi

echo "=== Download Complete ==="
echo "Data saved in: $(pwd)/data/raw/"
ls -lh data/raw/
