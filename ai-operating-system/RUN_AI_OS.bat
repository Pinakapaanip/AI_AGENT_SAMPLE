@echo off
setlocal
title AI Operating System Launcher

cd /d "%~dp0"

echo.
echo ==========================================
echo   Autonomous AI Operating System
echo ==========================================
echo.
echo This launcher will:
echo   1. Create a Python virtual environment
echo   2. Install all required Python packages
echo   3. Create a local .env file
echo   4. Install Playwright browser support
echo   5. Start the backend API and Streamlit UI
echo.

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run_windows.ps1"

echo.
echo Launcher finished. You can close this window.
pause

