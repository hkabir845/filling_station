@echo off
REM Start Both Backend and Frontend Servers

echo ================================
echo Starting Filling Station ERP
echo ================================

echo.
echo This will start both backend and frontend servers.
echo Press Ctrl+C in each window to stop the servers.
echo.

REM Start Backend
start "Filling Station ERP - Backend" cmd /k "cd backend && start.bat"

REM Wait a bit
timeout /t 3

REM Start Frontend
start "Filling Station ERP - Frontend" cmd /k "cd frontend && start.bat"

echo.
echo Both servers are starting in separate windows...
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/api/docs
echo.

pause

















