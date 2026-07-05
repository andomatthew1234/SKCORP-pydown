@echo off
:: SKCORP Test Installation Script
:: This script runs completely silently via hub.py.
:: It creates a verification file in the temporary folder to prove it executed.

echo Installation of Test App was successful! > "%TEMP%\SKCORP_Test_App_Success.txt"

:: Exit cleanly
exit /b 0