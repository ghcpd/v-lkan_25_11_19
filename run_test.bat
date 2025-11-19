@echo off
REM Event Management System - Test Runner for Windows
REM Executes full E2E testing pipeline with pytest

echo =========================================
echo Event Management System - Test Suite
echo =========================================
echo.

REM Activate virtual environment if it exists
if exist venv (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo Virtual environment activated
    echo.
)

REM Create reports directory
if not exist reports mkdir reports

REM Get timestamp (simplified for Windows)
set REPORT_FILE=reports\test_report.json

echo Running comprehensive test suite...
echo.

REM Run unit tests
echo 1. Running unit tests...
python -m pytest tests\test_api.py -v --tb=short

if errorlevel 1 (
    echo Unit tests failed
    set TESTS_FAILED=1
) else (
    echo Unit tests passed
)
echo.

REM Run integration tests
echo 2. Running integration tests...
python -m pytest tests\test_integration.py -v --tb=short

if errorlevel 1 (
    echo Integration tests failed
    set TESTS_FAILED=1
) else (
    echo Integration tests passed
)
echo.

REM Run all tests with coverage
echo 3. Running all tests with coverage...
python -m pytest tests/ -v --cov=backend --cov-report=html --cov-report=term

if errorlevel 1 (
    echo Some tests failed
    set TESTS_FAILED=1
) else (
    echo All tests passed with coverage
)
echo.

REM Display summary
echo =========================================
if defined TESTS_FAILED (
    echo Some tests failed. Please review the output above.
) else (
    echo All tests passed successfully!
)
echo =========================================
echo.

echo Test Reports:
echo   - Coverage report:    reports\htmlcov\index.html
echo.

REM Exit with appropriate code
if defined TESTS_FAILED exit /b 1
exit /b 0
