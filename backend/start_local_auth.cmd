@echo off
setlocal
cd /d "%~dp0"
call setup_python.cmd
if errorlevel 1 goto failed
".venv\Scripts\python.exe" setup_local_env.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "from pathlib import Path; from dotenv import dotenv_values; import sys; sys.exit(0 if dotenv_values(Path('..') / '.env').get('SSH_HOST') else 1)"
if errorlevel 1 goto local_stores
echo AWS mode: keep start_ssh_tunnel.cmd running in a separate terminal first.
goto migrate
:local_stores
cd ..
docker compose -f docker-compose.local.yml up -d --wait
if errorlevel 1 goto failed
cd backend
:migrate
".venv\Scripts\python.exe" create_user_table.py
if errorlevel 1 goto failed
echo API will run at http://127.0.0.1:8000 . Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
exit /b %errorlevel%
:failed
echo Failed. Check the SSH tunnel for AWS mode, or Docker Desktop for local mode. See README_AUTH.md.
pause
exit /b 1
