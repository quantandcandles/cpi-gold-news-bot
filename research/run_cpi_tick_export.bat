@echo off
rem saves gold ticks around past CPI releases from the open MT5 into data\ticks
cd /d "%~dp0"
"..\.venv\Scripts\python.exe" export_cpi_ticks.py
pause
