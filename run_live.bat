@echo off
setlocal
cd /d "%~dp0"

echo.
echo ============================================================
echo   Backchannel AI - LIVE (VB-Cable)
echo ============================================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found. Running setup first...
    call setup.bat
    if errorlevel 1 exit /b 1
)

if not exist ".env" (
    copy /Y .env.example .env >nul
    echo Created .env with AUDIO_DEVICE_NAME=CABLE Output
)

call venv\Scripts\activate.bat

echo.
echo --- Step 1: List audio devices ---
echo     Look for CABLE Output under INPUT devices.
echo.
python backend\audio_capture.py
echo.

set /p CONT="Press Enter to start LIVE server (or Ctrl+C to cancel)..."

echo.
echo --- Step 2: Starting server ---
echo     Open in browser:  http://localhost:8000
echo     On phone (same WiFi):  http://YOUR-IP:8000   (run ipconfig)
echo.
echo     Play YouTube with OUTPUT set to VB-Cable to test transcripts.
echo     Press Ctrl+C to stop.
echo.

cd backend
python main.py
