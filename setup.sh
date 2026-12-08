#!/bin/bash
# One-time setup: creates a Python virtual environment with the tool's dependencies.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
echo "Setup done. Next: ./start-chrome.sh"
