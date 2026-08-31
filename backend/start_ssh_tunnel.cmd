@echo off
setlocal
cd /d "%~dp0"
call setup_python.cmd
if errorlevel 1 goto failed
".venv\Scripts\python.exe" start_ssh_tunnel.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check the SSH settings in ..\.env. Do not share private keys or passwords.
pause
exit /b 1
