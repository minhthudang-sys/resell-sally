#!/bin/bash
# Opens the Chrome window the form filler attaches to. The work is done by tools/start_chrome.py.
cd "$(dirname "$0")" && exec .venv/bin/python tools/start_chrome.py "$@"
