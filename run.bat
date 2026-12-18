@echo off
title FoodVerse Court POS & KDS
cd /d "%~dp0"

echo ===================================================
echo     Launching FoodVerse Court Desktop Suite
echo ===================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found! Setting up environment...
    python -m venv .venv
    .\.venv\Scripts\pip install -r requirements.txt
)

echo Starting application...
start "" ".\.venv\Scripts\pythonw.exe" main.py
exit
