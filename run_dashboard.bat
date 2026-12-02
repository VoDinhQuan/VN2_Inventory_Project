@echo off
title VN2 Inventory Management System
cd /d "%~dp0"
.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
pause
