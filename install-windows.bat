@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title ProximV Launcher — Instalator Windows

echo ================================================
echo   ProximV Launcher v7.3.0 by Panixyu (Windows)
echo ================================================
echo.

set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"

where python >nul 2>nul
if errorlevel 1 (
    echo [BLAD] Nie znaleziono Pythona 3!
    echo Zainstaluj go poleceniem: winget install Python.Python.3.12
    echo albo pobierz ze strony https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [INFO] Instaluje PySide6 (interfejs graficzny)...
python -m pip install --upgrade pip >nul 2>nul
python -m pip install -r "%APP_DIR%\requirements.txt"
if errorlevel 1 (
    echo [BLAD] Nie udalo sie zainstalowac PySide6.
    pause
    exit /b 1
)

echo [INFO] Tworze ikone i skrot na pulpicie...
python -c "import os, sys; from PySide6.QtCore import Qt; from PySide6.QtGui import QPainter, QImage; from PySide6.QtSvg import QSvgRenderer; from PySide6.QtWidgets import QApplication; app=QApplication([]); r=QSvgRenderer(r'%APP_DIR%\icon.svg'); img=QImage(256,256,QImage.Format.Format_ARGB32); img.fill(Qt.GlobalColor.transparent); p=QPainter(img); r.render(p); p.end(); img.save(r'%APP_DIR%\icon.png','PNG'); img.save(r'%APP_DIR%\icon.ico','ICO')" >nul 2>nul

powershell -NoProfile -Command ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "$desktop = [Environment]::GetFolderPath('Desktop'); " ^
  "$lnk = $ws.CreateShortcut(\"$desktop\ProximV Launcher.lnk\"); " ^
  "$pyw = (Get-Command pythonw -ErrorAction SilentlyContinue).Source; " ^
  "if (-not $pyw) { $pyw = 'python' }; " ^
  "$lnk.TargetPath = $pyw; " ^
  "$lnk.Arguments = '\"%APP_DIR%\mc_gui.py\"'; " ^
  "$lnk.WorkingDirectory = '%APP_DIR%'; " ^
  "if (Test-Path '%APP_DIR%\icon.ico') { $lnk.IconLocation = '%APP_DIR%\icon.ico' }; " ^
  "$lnk.Description = 'ProximV Launcher by Panixyu'; " ^
  "$lnk.Save()"

echo.
echo [OK] Gotowe! Skrot 'ProximV Launcher' jest na pulpicie.
echo [INFO] Jesli nie masz Javy 21, zainstaluj ja poleceniem:
echo        winget install EclipseAdoptium.Temurin.21.JRE
echo.
pause
