@echo off
TITLE Minecraft Username Sniper
color 0A
cls

echo.
echo ========================================
echo   Minecraft Username Sniper
echo   Starting...
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERROR] Python is not installed!
    echo.
    echo Please download Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo [*] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        color 0C
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if dependencies are installed
pip show requests >nul 2>&1
if errorlevel 1 (
    echo [*] Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        color 0C
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if config exists
if not exist "config\config.json" (
    echo [*] First-time setup detected...
    python setup_wizard.py
)

REM Run the sniper
cls
python main.py

REM Keep window open if there was an error
if errorlevel 1 (
    echo.
    echo [ERROR] Program exited with error
    pause
)

REM Deactivate virtual environment
call venv\Scripts\deactivate.bat