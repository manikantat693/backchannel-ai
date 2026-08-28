@echo off
REM Backchannel AI - Quick start script for Windows

echo Starting Backchannel AI...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found — running setup.bat...
    call "%~dp0setup.bat"
    if errorlevel 1 exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo Creating .env from .env.example...
    copy .env.example .env
)

REM Activate virtual environment
call venv\Scripts\activate

echo Configuration looks good!
echo.
echo Tip: run list_devices.bat first to confirm CABLE Output is visible.
echo Connect your phone to: http://YOUR-LOCAL-IP:8000
echo (Find your IP with: ipconfig)
echo.
echo Starting LIVE server (system audio)...
echo.

REM Start the LIVE server (not demo)
cd backend
python main.py
