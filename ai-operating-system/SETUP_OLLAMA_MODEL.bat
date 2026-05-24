@echo off
setlocal
title LocalOS Ollama Setup

where ollama >nul 2>nul
if errorlevel 1 (
    echo Ollama is not installed.
    echo Install it from https://ollama.com/download
    pause
    exit /b 1
)

echo Pulling the fast local phi3 mini model. This may take a while.
ollama pull phi3:mini
pause
