"""Settings from config.local.yaml, with defaults for anything not set.

Usage: python tools/config.py <key>    print one setting
"""
import os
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
    "vinted_ui_language": "auto",  # language the Vinted site shows: auto, en or de
    "chrome_path": "",  # empty: tools/start_chrome.py finds Chrome itself
}


def _path(value) -> Path:
    return Path(os.path.expandvars(str(value))).expanduser()


def load_config() -> dict:
    config = dict(DEFAULTS)
    if CONFIG_PATH.exists():
        import yaml

        local = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
        config.update({k: v for k, v in local.items() if v is not None})
    config["vinted_site"] = config["vinted_site"].rstrip("/")
    config["chrome_profile_dir"] = str(_path(config["chrome_profile_dir"]))
    config["items_dir"] = str(ROOT / _path(config["items_dir"]))
    config["chrome_path"] = str(_path(config["chrome_path"])) if config["chrome_path"] else ""
    return config


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in DEFAULTS:
        sys.exit(__doc__)
    print(load_config()[sys.argv[1]])
