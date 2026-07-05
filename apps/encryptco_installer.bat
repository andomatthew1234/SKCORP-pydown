@echo off
setlocal EnableDelayedExpansion

set "INSTALL_DIR=%USERPROFILE%\EncryptCo"
set "ZIP_FILE=%TEMP%\encryptco_release.zip"
set "URL=https://github.com/andomatthew1234/encryptco/releases/latest/download/encryptco.zip"

:: ==========================
:: DOWNLOAD
:: ==========================
powershell -Command "Invoke-WebRequest -Uri '%URL%' -OutFile '%ZIP_FILE%'"
if not exist "%ZIP_FILE%" exit /b 1

:: ==========================
:: CLEAN OLD INSTALL & EXTRACT
:: ==========================
if exist "%INSTALL_DIR%" rmdir /s /q "%INSTALL_DIR%"
mkdir "%INSTALL_DIR%"

powershell -Command "Expand-Archive -Force '%ZIP_FILE%' '%INSTALL_DIR%'"
if errorlevel 1 exit /b 1

:: ==========================
:: FIND AND RUN setup.bat
:: ==========================
set "FOUND="
for /r "%INSTALL_DIR%" %%F in (setup.bat) do (
    set "FOUND=%%F"
    goto launch
)
exit /b 1

:launch
:: Move into the extracted directory so the setup script has correct path context
cd /d "%INSTALL_DIR%"
call "!FOUND!"

exit /b 0