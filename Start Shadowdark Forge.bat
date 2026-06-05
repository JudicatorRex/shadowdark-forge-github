@echo off
setlocal

set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

if not exist ".venv\Scripts\python.exe" (
    echo Creating local Python environment...
    if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
        "%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv
    ) else (
        python -m venv .venv
    )
)

echo Installing/updating app requirements...
".venv\Scripts\python.exe" -m pip install -r requirements.txt

echo Starting Shadowdark Forge...
start "" "http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
