@echo off
REM AI Employee - Silver Tier Setup Script
REM This script installs all required dependencies

echo ========================================
echo AI Employee - Silver Tier Setup
echo ========================================
echo.

REM Step 1: Install Python dependencies
echo [1/4] Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)
echo.

REM Step 2: Install Playwright browsers
echo [2/4] Installing Playwright browsers (this may take a few minutes)...
python -m playwright install chromium
if errorlevel 1 (
    echo WARNING: Playwright browser installation failed - you can run 'python -m playwright install chromium' later
)
echo.

REM Step 3: Install Playwright system dependencies
echo [3/4] Installing Playwright system dependencies...
python -m playwright install-deps chromium 2>nul
if errorlevel 1 (
    echo WARNING: System dependencies installation skipped (requires admin)
)
echo.

REM Step 4: Verify installation
echo [4/4] Verifying installation...
python -c "import playwright; print('Playwright: OK')"
python -c "import googleapiclient; print('Google API: OK')"
node -e "console.log('Node.js: OK')"
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. For Gmail watcher: Place credentials.json in project root
echo 2. For Email MCP: Set SMTP_USER and SMTP_PASS environment variables
echo 3. Run: python AI_Employee_Vault\scripts\orchestrator.py AI_Employee_Vault
echo.
pause
