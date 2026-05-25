@echo off
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    start "" powershell -WindowStyle Hidden -Command "& '%~dp0.venv\Scripts\python.exe' '%~dp0main.py'"
) else (
    start "" powershell -WindowStyle Hidden -Command "python '%~dp0main.py'"
)

exit