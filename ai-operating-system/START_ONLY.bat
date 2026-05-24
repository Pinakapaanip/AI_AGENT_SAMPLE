@echo off
setlocal
title AI Operating System Start
cd /d "%~dp0"
set ELECTRON_RUN_AS_NODE=

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start_backend_window.ps1"

npm run dev
pause
