#!/bin/bash
# Opens a separate Chrome window that the form filler can attach to.
# It uses its own profile folder, so log in to Vinted once in this window; the login is remembered.
# Site, port, profile folder and Chrome path come from config.local.yaml (defaults if it doesn't exist).
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo "Run ./setup.sh first"; exit 1
fi
SITE="$(.venv/bin/python tools/config.py vinted_site)"
PORT="$(.venv/bin/python tools/config.py chrome_port)"
PROFILE="$(.venv/bin/python tools/config.py chrome_profile_dir)"
CHROME="$(.venv/bin/python tools/config.py chrome_path)"
if [ ! -x "$CHROME" ]; then
  echo "Google Chrome not found at $CHROME (set chrome_path in config.local.yaml)"; exit 1
fi
"$CHROME" --remote-debugging-port="$PORT" --user-data-dir="$PROFILE" --no-first-run "$SITE" >/dev/null 2>&1 &
echo "Chrome started. Log in to $SITE in that window if you aren't already, then run:"
echo "  .venv/bin/python tools/fill_listing.py items/<item-folder>"
