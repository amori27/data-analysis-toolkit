#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR"

echo "=========================================="
echo "  Data Analysis Portfolio — Full Pipeline"
echo "=========================================="
echo ""

# Step 1: Setup
echo "[1/5] Checking environment..."
bash scripts/setup.sh

# Step 2: Download data
echo "[2/5] Downloading datasets..."
bash scripts/download_data.sh

# Step 3: Seed database
echo "[3/5] Seeding database..."
python -m src.main seed

# Step 4: Analyze
echo "[4/5] Running analyses..."
python -m src.main analyze all

# Step 5: Report
echo "[5/5] Generating report..."
python -m src.main report

echo ""
echo "=========================================="
echo "  Pipeline Complete!"
echo "=========================================="
echo ""
echo "Charts:     $(pwd)/output/"
echo "Report:     $(pwd)/reports/data_analysis_report.html"
echo "Database:   $(pwd)/data/analysis.db"
echo ""

# Show quick stats
python3 -c "
import json
from pathlib import Path
results_file = Path('output/results.json')
if results_file.exists():
    results = json.loads(results_file.read_text())
    if 'revenue_trends' in results:
        rev = results['revenue_trends']
        total = sum(r['revenue'] for r in rev if r.get('revenue'))
        print(f'  Total Revenue: \${total:,.2f}')
    if 'covid_top_countries' in results:
        print(f'  Countries Analyzed: {len(results[\"covid_top_countries\"])}')
    if 'rfm_segments' in results:
        print(f'  Customer Segments: {len(results[\"rfm_segments\"])}')
    if 'top_products' in results:
        print(f'  Top Products: {len(results[\"top_products\"])}')
"
