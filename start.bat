@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto deps
where py >nul 2>&1
if errorlevel 1 (python -m venv .venv) else (py -3 -m venv .venv)
if errorlevel 1 goto failed
:deps
.venv\Scripts\python -c "import app" 2>nul
if errorlevel 1 (
 .venv\Scripts\python -m pip install -r requirements.txt
 if errorlevel 1 goto failed
)
.venv\Scripts\python app.py %*
exit /b %errorlevel%
:failed
echo Check Python 3.11+ and pip.
pause
exit /b 1
