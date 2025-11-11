@echo off
REM Quick Start Script - One Click Setup and Run

echo ===============================================
echo Filling Station ERP - Quick Start
echo ===============================================
echo.

REM Check if PostgreSQL is running
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.10+
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found! Please install Node.js 18+
    pause
    exit /b 1
)

echo Setup Steps:
echo 1. Backend - Installing dependencies...
if not exist "backend\venv\" (
    cd backend
    call setup.bat
    cd ..
)

echo 2. Frontend - Installing dependencies...
if not exist "frontend\node_modules\" (
    cd frontend
    call setup.bat
    cd ..
)

echo.
echo ===============================================
echo IMPORTANT: Setup PostgreSQL Database First!
echo ===============================================
echo.
echo Before starting the servers, make sure PostgreSQL is set up:
echo   1. Create database: filling_station_erp
echo   2. Create user: postgres (or update .env file)
echo.
echo You can use the SQL commands:
echo   CREATE DATABASE filling_station_erp;
echo   CREATE USER postgres WITH PASSWORD 'password';
echo   GRANT ALL PRIVILEGES ON DATABASE filling_station_erp TO postgres;
echo.
pause

echo.
echo Starting servers...
echo.
start-all.bat

















