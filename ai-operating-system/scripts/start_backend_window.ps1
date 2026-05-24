$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Virtual environment not found. Run RUN_AI_OS.bat first."
}

$Ollama = Get-Command ollama -ErrorAction SilentlyContinue
if ($Ollama) {
    try {
        Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
        Write-Host "Ollama: already running"
    }
    catch {
        Write-Host "Ollama: starting local AI server"
        Start-Process -FilePath $Ollama.Source -ArgumentList "serve" -WindowStyle Hidden
        Start-Sleep -Seconds 4
    }
}
else {
    Write-Host "Ollama is not installed. Install it from https://ollama.com/download"
}

$connections = netstat -ano | Select-String ":8000"
foreach ($connection in $connections) {
    $parts = ($connection.ToString() -split "\s+") | Where-Object { $_ }
    $processId = $parts[-1]
    if ($processId -match "^\d+$" -and $processId -ne "0") {
        Stop-Process -Id ([int]$processId) -Force -ErrorAction SilentlyContinue
    }
}

$command = "cd /d `"$ProjectRoot`" && `"$Python`" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-Process -FilePath "cmd.exe" -ArgumentList @("/k", $command) -WindowStyle Normal
Start-Sleep -Seconds 5
Write-Host "Backend:" (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8000/api/health").Content
