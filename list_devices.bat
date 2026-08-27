@echo off
REM List PortAudio devices — confirm "CABLE Output" appears under INPUT
echo Listing audio devices...
echo.
cd /d "%~dp0"
if exist "venv\Scripts\activate.bat" call venv\Scripts\activate.bat
python backend\audio_capture.py
echo.
pause
