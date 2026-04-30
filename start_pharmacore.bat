@echo off
cd /d "%~dp0"

echo [1/4] Checking Virtual Environment...
if not exist .venv (
    echo Creating virtual environment...
    py -m venv .venv
)

echo [2/4] Activating Virtual Environment...
call .venv\Scripts\activate

echo [3/4] Ensuring dependencies are up to date...
pip install -r pharmacore\requirements.txt

echo [4/4] Starting Pharmacore Intelligence...
py -m pharmacore.run

pause
