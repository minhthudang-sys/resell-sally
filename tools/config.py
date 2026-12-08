"""Settings from config.local.yaml, with defaults for anything not set.

Usage: python tools/config.py <key>    print one setting (used by start-chrome.sh)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.local.yaml"
DEFAULTS = {
    "vinted_site": "https://www.vinted.de",
    "currency": "EUR",
    "items_dir": "items",
    "chrome_port": 9222,
    "chrome_profile_dir": "~/.vinted-chrome-profile",
    "chrome_path": "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
}


def load_config() -> dict:
    config = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        import yaml

        local = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
        config.update({k: v for k, v in local.items() if v is not None})
    config["vinted_site"] = config["vinted_site"].rstrip("/")
    config["chrome_profile_dir"] = str(Path(config["chrome_profile_dir"]).expanduser())
    config["items_dir"] = str(ROOT / Path(config["items_dir"]).expanduser())
    return config


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in DEFAULTS:
        sys.exit(__doc__)
    print(load_config()[sys.argv[1]])
