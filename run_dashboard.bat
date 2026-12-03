@echo off
setlocal
title VN2 Intelligence - Retail Inventory Decision Support
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Missing .venv. Please follow README.md to install the project environment.
  pause
  exit /b 1
)
set PYTHONUTF8=1
.venv\Scripts\python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
pause
endlocal
