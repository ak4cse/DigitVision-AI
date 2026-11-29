@echo off
title DigitVision AI - One-Click Launcher
color 0B
echo =======================================================
echo          DIGITVISION AI - TEAM RUNNER
echo =======================================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in PATH!
    echo Please install Python 3.10+ from python.org and check 'Add Python to PATH'.
    pause
    exit /b
)

:: Check if virtual environment exists
if not exist "venv" (
    echo [INFO] Creating virtual environment 'venv'...
    python -m venv venv
    echo [INFO] Installing requirements (this happens only once)...
    call venv\Scripts\activate
    pip install --upgrade pip
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)

echo.
echo =======================================================
echo [SUCCESS] Environment ready! Launching DigitVision AI...
echo Access in your browser at: http://localhost:5000
echo =======================================================
echo.

:: Open browser after 2 seconds in background
start "" cmd /c "timeout /t 2 >nul & start http://localhost:5000"

:: Start Flask server
python app.py
pause
