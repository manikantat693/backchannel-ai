@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo.
echo ============================================================
echo   Backchannel AI - Windows one-time setup
echo ============================================================
echo.

REM --- Python ---
where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.10+ from https://python.org
    echo         Check "Add Python to PATH" during install.
    pause
    exit /b 1
)

for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo Found %%v
echo.

REM --- venv ---
if not exist "venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create venv.
        pause
        exit /b 1
    )
)

call venv\Scripts\activate.bat

echo Upgrading pip...
python -m pip install --upgrade pip -q

echo Installing dependencies (first run may take a few minutes)...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] pip install failed.
    pause
    exit /b 1
)

REM --- .env ---
if not exist ".env" (
    echo Creating .env from .env.example...
    copy /Y .env.example .env >nul
)

echo.
echo ============================================================
echo   Setup complete!
echo ============================================================
echo.
echo NEXT - Sound routing (VB-Cable):
echo   1. Settings ^> System ^> Sound ^> OUTPUT
echo      Set to: Speakers (2- VB-Audio Virtual Cable)
echo   2. INPUT should be: CABLE Output (2- VB-Audio Virtual Cable)
echo   3. Optional: hear audio on laptop via
echo      Input ^> CABLE Output ^> Device properties ^> Listen to this device
echo.
echo THEN run:  run_live.bat
echo.
pause
