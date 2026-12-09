#!/bin/bash
# One-time setup on macOS/Linux. The work is done by tools/setup.py.
cd "$(dirname "$0")" && exec python3 tools/setup.py "$@"
