@echo off
REM Start Backend Server

echo Starting Backend Server...

REM Activate virtual environment
call venv\Scripts\activate

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause

















