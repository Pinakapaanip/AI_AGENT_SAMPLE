$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Virtual environment not found. Run RUN_AI_OS.bat first."
}

New-Item -ItemType Directory -Force -Path "logs" | Out-Null

function Stop-Port {
    param([int]$Port)
    $connections = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    foreach ($connection in $connections) {
        Stop-Process -Id $connection.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}

Stop-Port 8000
$ApiOut = Join-Path $ProjectRoot "logs\api.log"
$ApiErr = Join-Path $ProjectRoot "logs\api.err.log"

Start-Process -FilePath $Python `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000") `
    -WorkingDirectory $ProjectRoot `
    -RedirectStandardOutput $ApiOut `
    -RedirectStandardError $ApiErr `
    -WindowStyle Hidden

Start-Sleep -Seconds 5

Write-Host "Backend:" (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8000/api/health").Content
Write-Host ""
Write-Host "Local backend is ready for the desktop app."
Write-Host "Logs: logs\api.log, logs\api.err.log"
