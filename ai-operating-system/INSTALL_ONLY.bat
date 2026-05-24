@echo off
setlocal
title AI Operating System Installer
cd /d "%~dp0"

powershell -NoProfile -ExecutionPolicy Bypass -Command "Set-Location '%~dp0'; if (-not (Test-Path '.venv\Scripts\python.exe')) { python -m venv .venv }; .\.venv\Scripts\python.exe -m pip install --upgrade pip; .\.venv\Scripts\pip.exe install -r requirements-windows.txt; if (-not (Test-Path '.env')) { Copy-Item '.env.example' '.env' }; (Get-Content '.env') -replace '^DATABASE_URL=.*','DATABASE_URL=sqlite+aiosqlite:///./aios.db' | Set-Content '.env'; try { .\.venv\Scripts\python.exe -m playwright install chromium } catch { Write-Host 'Playwright install failed; app can still start.' }"

echo.
echo Install complete.
pause
