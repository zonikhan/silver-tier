@echo off
REM Start AI Employee - Bronze Tier
REM Usage: start-ai-employee.bat [vault_path]

cd /d "%~dp0"

if "%1"=="" (
    set VAULT=..\AI_Employee_Vault
) else (
    set VAULT=%1
)

echo Starting AI Employee...
python scripts\start.py "%VAULT%"
