@echo off
rem setup.bat - makes the .venv folder and installs what the bot needs (Windows)
cd /d "%~dp0"
py -3 -m venv .venv || python -m venv .venv
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
echo.
echo Setup done. Next: python check.py
pause
