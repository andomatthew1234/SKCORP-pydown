@echo off
setlocal enabledelayedexpansion

:: --- DYNAMIC DESKTOP DETECTION ---
for /f "tokens=2*" %%A in ('reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders" /v Desktop 2^>nul') do (
    set "RAW_DESKTOP=%%B"
)
call set "DESKTOP_DIR=%RAW_DESKTOP%"

:: Define URLs and Paths
set "REPO_ZIP_URL=https://github.com/andomatthew1234/tla/archive/refs/heads/main.zip"
set "ZIP_FILE=%TEMP%\ConvertTLA_Latest.zip"
set "EXTRACT_DIR=%DESKTOP_DIR%\ConvertTLA"

powershell -Command "Invoke-WebRequest -Uri '%REPO_ZIP_URL%' -OutFile '%ZIP_FILE%'"
if %ERRORLEVEL% neq 0 exit /b 1

if exist "%EXTRACT_DIR%" rmdir /s /q "%EXTRACT_DIR%"
powershell -Command "Expand-Archive -Path '%ZIP_FILE%' -DestinationPath '%EXTRACT_DIR%' -Force"

set "REPO_INNER_DIR=%EXTRACT_DIR%\tla-main"

if exist "%REPO_INNER_DIR%" (
    cd /d "%REPO_INNER_DIR%"
    if exist "installer.bat" (
        call "installer.bat"
    ) else (
        exit /b 1
    )
) else (
    exit /b 1
)

exit /b 0