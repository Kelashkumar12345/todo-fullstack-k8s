@echo off
REM Quick test runner script for Backend API tests (Windows)

setlocal enabledelayedexpansion

echo ================================
echo Backend API Test Suite Runner
echo ================================
echo.

REM Parse command line arguments
set "TEST_TARGET=%~1"
if "%TEST_TARGET%"=="" set "TEST_TARGET=all"

set "VERBOSE=%~2"
if "%VERBOSE%"=="" set "VERBOSE=-v"

echo Test Target: %TEST_TARGET%
echo Verbosity: %VERBOSE%
echo.

REM Main test execution
if "%TEST_TARGET%"=="all" (
    echo Running: All Backend Tests
    pytest %VERBOSE%
    goto :success
)

if "%TEST_TARGET%"=="tasks" (
    echo Running: Task CRUD Tests
    pytest %VERBOSE% test_tasks.py
    goto :success
)

if "%TEST_TARGET%"=="auth" (
    echo Running: Authentication Tests
    pytest %VERBOSE% test_auth.py
    goto :success
)

if "%TEST_TARGET%"=="isolation" (
    echo Running: User Isolation Tests
    pytest %VERBOSE% test_isolation.py
    goto :success
)

if "%TEST_TARGET%"=="coverage" (
    echo Running tests with coverage report
    pytest --cov=../../backend --cov-report=term-missing --cov-report=html
    echo.
    echo Coverage report generated in htmlcov/index.html
    goto :success
)

if "%TEST_TARGET%"=="quick" (
    echo Running quick test suite (no verbose output)
    pytest -q
    goto :success
)

REM Unknown target - show help
echo Usage: run_tests.bat [TARGET] [VERBOSITY]
echo.
echo Targets:
echo   all        - Run all backend tests (default)
echo   tasks      - Run task CRUD tests only
echo   auth       - Run authentication tests only
echo   isolation  - Run user isolation tests only
echo   coverage   - Run with coverage report
echo   quick      - Run with minimal output
echo.
echo Verbosity:
echo   -v         - Verbose (default)
echo   -vv        - Extra verbose
echo   -q         - Quiet
echo.
echo Examples:
echo   run_tests.bat                    # Run all tests
echo   run_tests.bat tasks              # Run task tests
echo   run_tests.bat all -vv            # Run all with extra verbosity
echo   run_tests.bat coverage           # Run with coverage
goto :end

:success
echo.
echo. Test run complete
goto :end

:end
endlocal
