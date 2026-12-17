@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>nul
  if errorlevel 1 (
    echo Please install Python 3.11 or newer, then run this file again.
    pause
    exit /b 1
  )
  py -m venv .venv || goto failed
)
if not exist ".venv\asaan-installed.flag" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
  type nul > ".venv\asaan-installed.flag"
)
if /i "%~1"=="live" (
  ".venv\Scripts\python.exe" -m streamlit run app.py
) else (
  ".venv\Scripts\python.exe" -m streamlit run demo_app.py
)
exit /b %errorlevel%
:failed
echo Setup did not finish. Check the error above and try again.
pause
exit /b 1
