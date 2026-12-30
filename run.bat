@echo off

cd /d "%~dp0"

title OmniAgent AI

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" "launch\launch.py"
) else (
    python "launch\launch.py"
)

pause
