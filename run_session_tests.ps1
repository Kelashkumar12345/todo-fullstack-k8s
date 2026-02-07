# Session Debug Test Runner (PowerShell)
# =======================================
#
# This script runs the session debugging tests with proper environment setup.
#
# Usage:
#   .\run_session_tests.ps1 [-Password "your_password"]
#

param(
    [string]$Password = $env:TEST_USER_PASS
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Session Debug Test Suite" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set test credentials
$env:TEST_USER_EMAIL = "deewanjaswant@gmail.com"

if ($Password) {
    $env:TEST_USER_PASS = $Password
    Write-Host "Password provided" -ForegroundColor Green
} else {
    Write-Host "Using TEST_USER_PASS from environment" -ForegroundColor Yellow
}

Write-Host "Test User: $env:TEST_USER_EMAIL"
Write-Host ""

# Check if servers are running
Write-Host "[Pre-flight] Checking servers..." -ForegroundColor Yellow
try {
    $frontendStatus = (Invoke-WebRequest -Uri "http://localhost:3000" -Method Head -TimeoutSec 5 -ErrorAction SilentlyContinue).StatusCode
    Write-Host "Frontend: $frontendStatus" -ForegroundColor Green
} catch {
    Write-Host "Frontend: Not responding" -ForegroundColor Red
}

try {
    $backendStatus = (Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5 -ErrorAction SilentlyContinue).StatusCode
    Write-Host "Backend: $backendStatus" -ForegroundColor Green
} catch {
    Write-Host "Backend: Not responding" -ForegroundColor Red
}
Write-Host ""

# Clean previous test results
Write-Host "[Setup] Cleaning previous test results..." -ForegroundColor Yellow
if (Test-Path "test-results\screenshots") { Remove-Item "test-results\screenshots" -Recurse -Force }
if (Test-Path "test-results\videos") { Remove-Item "test-results\videos" -Recurse -Force }
New-Item -Path "test-results\screenshots" -ItemType Directory -Force | Out-Null
New-Item -Path "test-results\videos" -ItemType Directory -Force | Out-Null
Write-Host ""

# Install dependencies if needed
Write-Host "[Setup] Checking Playwright installation..." -ForegroundColor Yellow
try {
    python -c "import playwright" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Installing E2E test dependencies..." -ForegroundColor Yellow
        pip install -r tests\requirements-e2e.txt
        playwright install chromium
    } else {
        Write-Host "Playwright already installed" -ForegroundColor Green
    }
} catch {
    Write-Host "Error checking Playwright: $_" -ForegroundColor Red
}
Write-Host ""

# Run tests in headed mode (visible browser)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Running Tests (Headed Mode - Visible)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

pytest tests\e2e\test_session_debug.py -v -s --headed --slowmo=500

# Show results location
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Complete" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Screenshots: $PWD\test-results\screenshots" -ForegroundColor Green
Write-Host "Videos: $PWD\test-results\videos" -ForegroundColor Green
Write-Host "Network logs: $PWD\test-results\*.json" -ForegroundColor Green
Write-Host ""

# Open results folder
$openResults = Read-Host "Open results folder? (y/n)"
if ($openResults -eq 'y') {
    Invoke-Item "$PWD\test-results"
}
