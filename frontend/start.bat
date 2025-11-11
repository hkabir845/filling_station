@echo off
REM Start Frontend Server

echo Starting Frontend Server...

REM Check if node_modules exists
if not exist "node_modules\" (
    echo ERROR: node_modules not found!
    echo Please run setup.bat first
    pause
    exit /b 1
)

REM Start development server
npm run dev

pause

















