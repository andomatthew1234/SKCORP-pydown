@echo off
setlocal enabledelayedexpansion

:: --- STEP 1: DETECT DESKTOP ENVIRONMENT ---
set "DESKTOP_DIR="
if exist "%USERPROFILE%\Desktop" set "DESKTOP_DIR=%USERPROFILE%\Desktop"
if exist "%USERPROFILE%\OneDrive\Desktop" set "DESKTOP_DIR=%USERPROFILE%\OneDrive\Desktop"
if "%DESKTOP_DIR%"=="" set "DESKTOP_DIR=%USERPROFILE%\OneDrive"

set "TARGET_FOLDER=%DESKTOP_DIR%\CABINET"

:: --- STEP 2: DEPENDENCY INJECTION ---
python -m pip install --upgrade pip --quiet
python -m pip install pygame-ce --quiet
if %errorlevel% neq 0 (
    python -m pip install pygame --quiet
)

:: --- STEP 3: REPOSITORY EXTRACTION ---
set "REPO_URL=https://github.com/andomatthew1234/CABINET/archive/refs/heads/main.zip"
set "ZIP_FILE=%TEMP%\cabinet_source.zip"
set "EXTRACT_TEMP=%TEMP%\cabinet_extract"

powershell -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%REPO_URL%' -OutFile '%ZIP_FILE%'"

if exist "%EXTRACT_TEMP%" rmdir /s /q "%EXTRACT_TEMP%"
powershell -Command "Expand-Archive -Path '%ZIP_FILE%' -DestinationPath '%EXTRACT_TEMP%' -Force"

if exist "%TARGET_FOLDER%" rmdir /s /q "%TARGET_FOLDER%"
xcopy "%EXTRACT_TEMP%\CABINET-main\*" "%TARGET_FOLDER%\" /E /I /Y /Q >nul

del "%ZIP_FILE%"
rmdir /s /q "%EXTRACT_TEMP%"

:: --- STEP 4: SHORTCUT CREATION ---
set "SCRIPT_PATH=%TARGET_FOLDER%\other\welcome.py"
set "SHORTCUT_PATH=%DESKTOP_DIR%\THE CABINET.lnk"

powershell -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%'); $Shortcut.TargetPath = 'pythonw.exe'; $Shortcut.Arguments = '\"%SCRIPT_PATH%\"'; $Shortcut.WorkingDirectory = '%TARGET_FOLDER%'; $Shortcut.Description = 'Ignite The Cabinet'; $Shortcut.Save()"

:: --- STEP 5: SYSTEM WAKE ---
:: Launch using pythonw to prevent command prompt ghosting
start "" /d "%TARGET_FOLDER%" pythonw "%TARGET_FOLDER%\other\welcome.py"
exit /b 0