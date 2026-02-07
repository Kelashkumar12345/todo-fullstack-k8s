@echo off
REM Quick setup script for E2E tests (Windows)

echo ==========================================
echo Todo Fullstack E2E Test Setup
echo ==========================================

REM Check if in tests directory
if not exist "requirements.txt" (
    echo ERROR: Please run this script from the tests directory
    exit /b 1
)

REM Step 1: Install Python dependencies
echo.
echo Step 1: Installing Python dependencies...
pip install -r requirements.txt

REM Step 2: Install Playwright browsers
echo.
echo Step 2: Installing Playwright browsers...
playwright install chromium

REM Step 3: Setup environment file
echo.
echo Step 3: Setting up environment file...
if not exist ".env" (
    copy .env.example .env
    echo [32mCreated .env file from template[0m
    echo [33mPlease edit .env with your test credentials[0m
) else (
    echo [32m.env file already exists[0m
)

REM Step 4: Verify services
echo.
echo Step 4: Verifying services...
echo Checking frontend (http://localhost:3001)...
curl -s -o nul -w "%%{http_code}" http://localhost:3001 | findstr "200 301 302" >nul
if %errorlevel% equ 0 (
    echo [32mFrontend is running[0m
) else (
    echo [33mFrontend not responding. Make sure to start it with: cd ..\frontend ^&^& npm run dev[0m
)

echo Checking backend (http://localhost:8000)...
curl -s -o nul -w "%%{http_code}" http://localhost:8000/health | findstr "200" >nul
if %errorlevel% equ 0 (
    echo [32mBackend is running[0m
) else (
    echo [33mBackend not responding. Make sure to start it[0m
)

REM Step 5: Final instructions
echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env with your test credentials (if not done)
echo 2. Ensure both frontend and backend are running
echo 3. Run tests:
echo.
echo    # All tests (headless)
echo    pytest e2e/
echo.
echo    # Visual mode (debugging)
echo    pytest e2e/test_auth.py --headed --slowmo=500
echo.
echo    # Specific test
echo    pytest e2e/test_tasks.py::TestTaskCreation::test_create_task_with_title_only
echo.
echo For more details, see README.md
echo ==========================================
