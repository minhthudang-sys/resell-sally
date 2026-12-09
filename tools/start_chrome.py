"""Open a separate Chrome window that the form filler can attach to.

Usage:
    python tools/start_chrome.py                 start Chrome (or say it is already running)
    python tools/start_chrome.py --print-path    only print which Chrome would be used

Chrome gets its own profile folder, so log in to Vinted once in this window; the login is remembered.
Site, port, profile folder and Chrome path come from config.local.yaml (defaults if it doesn't exist).
Works on macOS, Windows and Linux.
"""
import argparse
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from config import load_config

LINUX_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]


def candidates():
    """Places Chrome is usually installed on this operating system."""
    if sys.platform == "darwin":
        return [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                Path.home() / "Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    if os.name == "nt":
        found = []
        for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            base = os.environ.get(var)
            if base:
                found.append(Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe")
        return found
    return [Path(p) for p in (shutil.which(n) for n in LINUX_NAMES) if p]


def find_chrome(config):
    """The configured chrome_path if set, otherwise the first installed Chrome found. None if there is none."""
    if config["chrome_path"]:
        path = Path(config["chrome_path"])
        return path if path.is_file() else None
    return next((p for p in candidates() if p.is_file()), None)


def port_in_use(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=1):
            return True
    except OSError:
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--print-path", action="store_true", help="only print the Chrome that would be used")
    args = parser.parse_args()
    config = load_config()
    chrome = find_chrome(config)

    if args.print_path:
        print(chrome or "not found")
        return
    if chrome is None:
        where = config["chrome_path"] or "the usual places"
        sys.exit(f"Google Chrome not found in {where}. Install it, or set chrome_path in config.local.yaml.")

    port = config["chrome_port"]
    if port_in_use(port):
        print(f"Chrome is already running with remote debugging on port {port}. Nothing to start.")
        return

    cmd = [str(chrome), f"--remote-debugging-port={port}", f"--user-data-dir={config['chrome_profile_dir']}",
           "--no-first-run", config["vinted_site"]]
    detach = {}
    if os.name == "nt":
        detach["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        detach["start_new_session"] = True
    subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **detach)
    print(f"Chrome started. Log in to {config['vinted_site']} in that window if you aren't already, then run:")
    print("  python tools/fill_listing.py items/<item-folder>")


if __name__ == "__main__":
    main()
