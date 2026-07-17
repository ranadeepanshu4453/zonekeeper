#!/usr/bin/env bash
# Self-Hosted Time API - macOS/Linux quick start
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting server on http://127.0.0.1:8000"
echo "Docs available at http://127.0.0.1:8000/docs"
echo "Press CTRL+C to stop."
echo ""

uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
