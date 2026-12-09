@echo off
rem One-time setup on Windows. The work is done by tools\setup.py.
cd /d "%~dp0"
py -3 tools\setup.py %* || python tools\setup.py %*
