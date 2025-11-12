@echo off
TITLE Minecraft Sniper - Setup
color 0B
cls

echo.
echo ============================================
echo   Minecraft Username Sniper - Setup
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo [ERROR] Python is not installed!
    echo.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 goto :error

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto :error

echo [4/4] Creating config files...
python setup_wizard.py
if errorlevel 1 goto :error

color 0A
echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo You can now run: start.bat
echo.
pause
exit /b 0

:error
color 0C
echo.
echo [ERROR] Setup failed!
pause
exit /b 1