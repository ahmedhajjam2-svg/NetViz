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
)

"env\Scripts\python.exe" -c "import PyQt6" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    "env\Scripts\pip.exe" install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo Starting NetViz...
"env\Scripts\python.exe" main.py
if errorlevel 1 pause
