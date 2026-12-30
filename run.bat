@echo off
cd /d "%~dp0"

if not exist "env\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv env
    if errorlevel 1 (
        echo Failed to create virtual environment. Make sure Python is installed and on PATH.
        pause
        exit /b 1
    )
    echo Installing dependencies...
    "env\Scripts\pip.exe" install -r requirements.txt
)

echo Starting NetViz...
"env\Scripts\python.exe" main.py
if errorlevel 1 pause
