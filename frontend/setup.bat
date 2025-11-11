@echo off
REM Windows Setup Script for Frontend

echo ================================
echo Frontend Setup - Filling Station ERP
echo ================================

REM Install dependencies
echo Installing Node.js dependencies...
call npm install

REM Create .env.local file if it doesn't exist
if not exist ".env.local" (
    echo Creating .env.local file...
    echo API_URL=http://localhost:8000 > .env.local
    echo WS_URL=ws://localhost:8000 >> .env.local
)

echo.
echo Setup complete!
echo.
echo To run the frontend:
echo   Run: npm run dev
echo.

pause

















