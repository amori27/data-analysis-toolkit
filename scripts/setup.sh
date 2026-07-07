#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_DIR"

echo "=== Data Analysis Portfolio — Setup ==="

if ! python3 -c "import pandas, numpy, plotly, requests" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install --break-system-packages -r requirements.txt
fi

echo ""
echo "Setup complete. Dependencies available."
