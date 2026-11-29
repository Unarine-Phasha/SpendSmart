@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\.venv\Scripts\python.exe py -3 -m venv backend\.venv
call backend\.venv\Scripts\activate.bat
python -m pip install -r backend\requirements.txt
python scripts\init_env.py
echo.
echo Configure DATABASE_URL in backend\.env for your PostgreSQL installation.
echo.
