@echo off
cd /d "%~dp0"

echo [1/3] Activating Virtual Environment...
if not exist .venv (
    echo Creating virtual environment...
    py -m venv .venv
)
call .venv\Scripts\activate

echo [2/3] Ensuring dependencies...
pip install -r pharmacore\requirements.txt

echo [3/3] Seeding Pharmacore Database...
py -m pharmacore.scripts.seed_data

echo Seed process complete.
pause
