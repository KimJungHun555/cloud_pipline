@echo off
setlocal
cd /d "%~dp0"
call setup_python.cmd
if errorlevel 1 goto failed
".venv\Scripts\python.exe" setup_local_env.py
if errorlevel 1 goto failed
".venv\Scripts\python.exe" create_user_table.py
if errorlevel 1 goto failed
echo.
echo Done. The PostgreSQL users table is ready.
pause
exit /b 0
:failed
echo.
echo Failed. Start PostgreSQL and check the settings in ..\.env.
echo For Docker dependencies, run start_local_auth.cmd first.
pause
exit /b 1
