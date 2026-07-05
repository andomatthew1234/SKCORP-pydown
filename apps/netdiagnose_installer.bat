@echo off
setlocal enabledelayedexpansion

:: 1. Check Python
python --version >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python
    goto install_deps
) 

py --version >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=py
    goto install_deps
)

:: Install silently via Winget if missing
winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements --silent
set PYTHON_CMD=python

:install_deps
:: 2. Install CustomTkinter
%PYTHON_CMD% -m pip install customtkinter --upgrade >nul

:: 3. Setup Desktop Environment
for /f "tokens=2*" %%A in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders" /v Desktop 2^>nul') do (
    set "RAW_DESKTOP=%%B"
)
call set "DESKTOP_DIR=%RAW_DESKTOP%"

set "TARGET_DIR=%DESKTOP_DIR%\NetDiagnose"
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"

:: 4. Download setup.py from GitHub
curl -sL "https://raw.githubusercontent.com/andomatthew1234/NetDiagnose/main/setup.py" -o "%TARGET_DIR%\setup.py"

if not exist "%TARGET_DIR%\setup.py" exit /b 1

:: 5. Launch Setup
start "" /d "%TARGET_DIR%" %PYTHON_CMD% setup.py
exit /b 0