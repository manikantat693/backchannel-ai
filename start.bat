@echo off
REM Backchannel AI - Quick start script for Windows

echo Starting Backchannel AI...
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then: venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo .env file not found!
    echo Copying .env.example to .env...
    copy .env.example .env
    echo.
    echo Please edit .env and add your ANTHROPIC_API_KEY
    echo Then run this script again.
    exit /b 1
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
