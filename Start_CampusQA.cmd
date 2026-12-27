@echo off
cd /d "%~dp0"
py -3 setup.py
if errorlevel 1 (
  echo Setup failed. Install Python 3 and try again.
  pause
  exit /b 1
)
py -3 campus_web.py
pause
