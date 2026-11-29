@echo off
setlocal
cd /d "%~dp0.."
if not exist backend\.venv\Scripts\python.exe (
 echo Run scripts\setup.bat first.
 exit /b 1
)
cd backend
call .venv\Scripts\activate.bat
alembic upgrade head
if errorlevel 1 (
 echo Database migration failed. Check that PostgreSQL is running and backend\.env is correct.
 pause
 exit /b 1
)
start "SpendSmart API" /D "%CD%" cmd /k "call .venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload"
start "SpendSmart Web" /D "%CD%\..\frontend" cmd /k "py -m http.server 5500"
