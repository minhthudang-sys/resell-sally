"""One-time setup: create .venv, install the requirements, and create config.local.yaml.

Usage: python tools/setup.py     (or ./setup.sh on macOS/Linux, setup.bat on Windows)

Run it with the Python you want to use (3.9 or newer). No Playwright browser is downloaded:
the tools attach to your own Google Chrome.
"""
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"


def venv_python():
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def main():
    if sys.version_info < (3, 9):
        sys.exit(f"Python 3.9 or newer is needed; this is {sys.version.split()[0]}.")
    if not venv_python().exists():
        print(f"Creating {VENV}")
        venv.create(VENV, with_pip=True)
    py = str(venv_python())
    subprocess.check_call([py, "-m", "pip", "install", "--upgrade", "pip"])
    subprocess.check_call([py, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")])

    local = ROOT / "config.local.yaml"
    if not local.exists():
        shutil.copyfile(ROOT / "config.example.yaml", local)
        print(f"Created {local.name}; edit it to set your Vinted site, currency and languages.")

    start = "start-chrome.bat" if os.name == "nt" else "./start-chrome.sh"
    print(f"Setup done. Next: {start}")


if __name__ == "__main__":
    main()
