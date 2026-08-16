#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "          SecureDelete"
echo "========================================"
echo

# Check Python
if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERROR] Python 3 is not installed."
    exit 1
fi

# First launch
if [ ! -x ".venv/bin/python" ]; then
    echo "[INFO] First launch detected."
    echo "[INFO] Creating virtual environment..."

    python3 -m venv .venv

    echo "[INFO] Installing dependencies..."

    .venv/bin/python -m pip install -r requirements-dev.txt

    echo
    echo "[OK] Initial setup completed."
    echo
fi

# Start application
echo "[INFO] Starting SecureDelete..."
echo

exec .venv/bin/python secure_delete.py