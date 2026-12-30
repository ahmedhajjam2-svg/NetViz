@echo off
cd /d "%~dp0"

set "PY_CMD=python"
py -3.13 --version >nul 2>&1
if not errorlevel 1 (
    set "PY_CMD=py -3.13"
) else (
    py -3.12 --version >nul 2>&1
    if not errorlevel 1 set "PY_CMD=py -3.12"
)

if not exist "env\Scripts\python.exe" (
    echo Creating virtual environment using %PY_CMD%...
    %PY_CMD% -m venv env
    if errorlevel 1 (
        echo Failed to create virtual environment. Make sure Python 3.10-3.13 is installed.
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
