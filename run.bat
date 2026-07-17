@echo off
REM Self-Hosted Time API - Windows quick start
REM Creates a virtual environment (first run only), installs deps, and starts the server.

cd /d "%~dp0"

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Starting server on http://127.0.0.1:8000
echo Docs available at http://127.0.0.1:8000/docs
echo Press CTRL+C to stop.
echo.

uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
