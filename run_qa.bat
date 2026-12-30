@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist .venv\Scripts\python.exe (
 where py >nul 2>&1
 if errorlevel 1 (python -m venv .venv) else (py -3 -m venv .venv)
)
.venv\Scripts\python -m pip install -r requirements-qa.txt || exit /b 1
if not defined BA_CHROME if not exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" (
 .venv\Scripts\python -m playwright install chromium || exit /b 1
)
.venv\Scripts\python run_qa.py %*
exit /b %errorlevel%
