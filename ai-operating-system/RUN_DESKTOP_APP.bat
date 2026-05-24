@echo off
setlocal enabledelayedexpansion
title AI Desktop App
cd /d "%~dp0"
set ELECTRON_RUN_AS_NODE=

cls
echo ============================================
echo   🤖 AI Operating System Desktop App
echo ============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo ❌ Python environment missing.
    echo Run INSTALL_ONLY.bat or RUN_AI_OS.bat first.
    echo.
    pause
    exit /b 1
)

if not exist "node_modules" (
    echo 📦 Installing packages...
    call npm install
    if errorlevel 1 (
        echo ❌ npm install failed
        pause
        exit /b 1
    )
)

echo.
echo ✅ Starting backend and frontend...
echo 🌐 Frontend will open at http://localhost:5173
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start_backend_window.ps1"
npm run dev

pause
