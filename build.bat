@echo off
setlocal
cd /d "%~dp0"
title VYRON - Build

echo ==========================================
echo          VYRON v1.0.2 BETA
echo ==========================================
echo.
echo [1/3] Installing application dependencies...
py -m pip install --upgrade pip
if errorlevel 1 goto :error
py -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo [2/3] Installing PyInstaller...
py -m pip install --upgrade pyinstaller
if errorlevel 1 goto :error

echo.
echo [3/3] Building VYRON...
py -m PyInstaller --noconfirm --clean VYRON.spec
if errorlevel 1 goto :error

echo.
echo Build completed.
echo EXE location: dist\VYRON.exe
pause
exit /b 0

:error
echo.
echo BUILD FAILED. Read the error message above.
pause
exit /b 1
