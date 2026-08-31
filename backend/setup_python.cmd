@echo off
rem Called from the other launchers; keeps this environment inside backend.
where uv >nul 2>nul
if errorlevel 1 goto pip_setup
uv sync --locked
exit /b %errorlevel%
:pip_setup
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 exit /b 1
)
".venv\Scripts\python.exe" -m ensurepip --upgrade
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pip install -r requirements.txt
exit /b %errorlevel%
