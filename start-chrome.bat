@echo off
rem Opens the Chrome window the form filler attaches to. The work is done by tools\start_chrome.py.
cd /d "%~dp0"
.venv\Scripts\python.exe tools\start_chrome.py %*
