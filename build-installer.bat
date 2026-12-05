@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   VYRON - Windows Installer erstellen
echo ============================================
echo.

echo [1/2] Erstelle VYRON.exe ...
call build.bat
if errorlevel 1 (
    echo.
    echo FEHLER: Der App-Build ist fehlgeschlagen.
    pause
    exit /b 1
)

set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"

if not defined ISCC (
    echo Inno Setup 6 wurde nicht gefunden.
    echo Bitte installieren: https://jrsoftware.org/isinfo.php
    pause
    exit /b 2
)

echo.
echo [2/2] Erstelle Setup-Assistent ...
"%ISCC%" VYRON.iss
if errorlevel 1 (
    echo.
    echo FEHLER: Inno Setup konnte das Setup nicht kompilieren.
    pause
    exit /b 3
)

echo.
echo Fertig! Setup liegt in:
echo %CD%\installer\VYRON_Setup_v1.0.2.exe
pause
