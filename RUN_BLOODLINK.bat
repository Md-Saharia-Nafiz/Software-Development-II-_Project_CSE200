@echo off
title BloodLink - Blood Donation Management System
cd /d "%~dp0"

echo ==========================================================
echo   BloodLink - Smart Blood Donation Management System
echo ==========================================================

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python is not installed or not added to PATH.
    echo Install Python 3.10+ from https://www.python.org and tick "Add python.exe to PATH".
    pause
    exit /b 1
)

python -c "import flask" >nul 2>nul
if errorlevel 1 (
    echo Installing required packages for the first time...
    python -m pip install -r requirements.txt
)

python -c "import webview" >nul 2>nul
if errorlevel 1 (
    echo Installing desktop window support ^(pywebview^)...
    python -m pip install pywebview
)

python main.py
if errorlevel 1 pause
