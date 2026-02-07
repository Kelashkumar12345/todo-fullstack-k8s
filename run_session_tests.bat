@echo off
REM Session Debug Test Runner
REM ==========================
REM
REM This script runs the session debugging tests with proper environment setup.
REM
REM Usage:
REM   run_session_tests.bat [password]
REM
REM If password is not provided, will use default TEST_USER_PASS from environment

echo ========================================
echo Session Debug Test Suite
echo ========================================
echo.

REM Set test credentials
set TEST_USER_EMAIL=deewanjaswant@gmail.com

if "%1"=="" (
    echo Using TEST_USER_PASS from environment or default
) else (
    set TEST_USER_PASS=%1
    echo Password provided via command line
)

echo Test User: %TEST_USER_EMAIL%
echo.

REM Check if servers are running
echo [Pre-flight] Checking servers...
curl -s -o nul -w "Frontend: %%{http_code}\n" http://localhost:3000
curl -s -o nul -w "Backend: %%{http_code}\n" http://localhost:8000/health
echo.

REM Clean previous test results
if exist test-results\screenshots rmdir /s /q test-results\screenshots
if exist test-results\videos rmdir /s /q test-results\videos
mkdir test-results\screenshots 2>nul
mkdir test-results\videos 2>nul

REM Install dependencies if needed
echo [Setup] Checking Playwright installation...
python -c "import playwright" 2>nul
if errorlevel 1 (
    echo Installing E2E test dependencies...
    pip install -r tests\requirements-e2e.txt
    playwright install chromium
) else (
    echo Playwright already installed
)
echo.

REM Run tests in headed mode (visible browser)
echo ========================================
echo Running Tests (Headed Mode - Visible)
echo ========================================
echo.

pytest tests\e2e\test_session_debug.py -v -s --headed --slowmo=500

REM Show results location
echo.
echo ========================================
echo Test Complete
echo ========================================
echo Screenshots: %cd%\test-results\screenshots
echo Videos: %cd%\test-results\videos
echo Network logs: %cd%\test-results\*.json
echo.

pause
