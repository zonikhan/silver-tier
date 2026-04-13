@echo off
REM AI Employee - Silver Tier Scheduler
REM This script sets up scheduled tasks for automatic execution

echo ========================================
echo AI Employee - Task Scheduler Setup
echo ========================================
echo.

REM Get the project directory
set PROJECT_DIR=%~dp0
set PROJECT_DIR=%PROJECT_DIR:~0,-1%

echo Project Directory: %PROJECT_DIR%
echo.

REM Task 1: Run Orchestrator every 5 minutes
echo [1/3] Creating task: AI Employee Orchestrator
schtasks /Create /TN "AI_Employee_Orchestrator" /TR "python %PROJECT_DIR%\AI_Employee_Vault\scripts\orchestrator.py %PROJECT_DIR%\AI_Employee_Vault" /SC MINUTE /MO 5 /F
if errorlevel 1 (
    echo ERROR: Failed to create Orchestrator task
) else (
    echo SUCCESS: Orchestrator task created (runs every 5 minutes)
)
echo.

REM Task 2: Run LinkedIn Auto-Poster every hour
echo [2/3] Creating task: LinkedIn Auto-Poster
schtasks /Create /TN "AI_Employee_LinkedIn" /TR "python %PROJECT_DIR%\scripts\auto_post_linkedin.py %PROJECT_DIR%\AI_Employee_Vault" /SC HOURLY /F
if errorlevel 1 (
    echo ERROR: Failed to create LinkedIn task
) else (
    echo SUCCESS: LinkedIn Auto-Poster task created (runs every hour)
)
echo.

REM Task 3: Run Watchers continuously (at startup)
echo [3/3] Creating task: AI Employee Watchers (Startup)
schtasks /Create /TN "AI_Employee_Watchers" /TR "python %PROJECT_DIR%\AI_Employee_Vault\scripts\orchestrator.py %PROJECT_DIR%\AI_Employee_Vault --watchers-only" /SC ONSTART /F
if errorlevel 1 (
    echo ERROR: Failed to create Watchers task
) else (
    echo SUCCESS: Watchers task created (runs at startup)
)
echo.

echo ========================================
echo Task Scheduler Setup Complete!
echo ========================================
echo.
echo Scheduled Tasks Created:
echo 1. AI_Employee_Orchestrator - Runs every 5 minutes
echo 2. AI_Employee_LinkedIn - Runs every hour
echo 3. AI_Employee_Watchers - Runs at system startup
echo.
echo To view tasks: taskschd.msc
echo To delete tasks: schtasks /Delete /TN "TaskName" /F
echo.
pause
