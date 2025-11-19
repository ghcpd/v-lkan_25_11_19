@echo off
REM Event Management System - Setup Script for Windows
REM This script installs dependencies, runs tests, and prepares directories

echo =========================================
echo Event Management System - Setup
echo =========================================
echo.

REM Check Python version
echo Checking Python version...
python --version
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)
echo Python check passed
echo.

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated
echo.

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Dependencies installed
echo.

REM Create necessary directories
echo Creating necessary directories...
if not exist backend mkdir backend
if not exist frontend mkdir frontend
if not exist tests mkdir tests
if not exist logs mkdir logs
if not exist data mkdir data
echo Directories created
echo.

REM Run tests
echo Running tests...
python -m pytest tests/ -v --tb=short

if errorlevel 1 (
    echo Some tests failed
    exit /b 1
) else (
    echo All tests passed
)
echo.

REM Display setup summary
echo =========================================
echo Setup completed successfully!
echo =========================================
echo.
echo Next steps:
echo 1. Run the application:
echo    python backend\app.py
echo.
echo 2. Or use Docker:
echo    docker build -t event-management .
echo    docker run -p 5000:5000 event-management
echo.
echo 3. Access the application:
echo    http://localhost:5000
echo.
echo 4. Run tests:
echo    run_test.bat
echo.
