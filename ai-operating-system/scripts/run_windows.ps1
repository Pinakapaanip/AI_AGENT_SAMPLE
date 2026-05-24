$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Step "Checking Python"
$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw "Python was not found. Install Python 3.12+ from https://www.python.org/downloads/ and tick 'Add python.exe to PATH'."
}
python --version

Write-Step "Creating virtual environment"
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$VenvPip = Join-Path $ProjectRoot ".venv\Scripts\pip.exe"

Write-Step "Upgrading pip"
& $VenvPython -m pip install --upgrade pip

Write-Step "Installing Python packages for Windows local run"
& $VenvPip install -r requirements-windows.txt

Write-Step "Creating local .env file"
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

$EnvContent = Get-Content ".env"
$EnvContent = $EnvContent | ForEach-Object {
    if ($_ -match "^DATABASE_URL=") {
        "DATABASE_URL=sqlite+aiosqlite:///./aios.db"
    }
    elseif ($_ -match "^AIOS_API_URL=") {
        "AIOS_API_URL=http://localhost:8000"
    }
    else {
        $_
    }
}
Set-Content -Path ".env" -Value $EnvContent

Write-Step "Installing Playwright Chromium"
try {
    & $VenvPython -m playwright install chromium
}
catch {
    Write-Host "Playwright browser install failed. The API/UI can still run; browser automation may need this later." -ForegroundColor Yellow
}

Write-Step "Starting API and UI"
& (Join-Path $PSScriptRoot "start_background.ps1")

Write-Step "Opening browser"
Write-Host "Use RUN_DESKTOP_APP.bat for the Electron desktop interface."

Write-Host ""
Write-Host "AI Operating System is starting." -ForegroundColor Green
Write-Host "Desktop: RUN_DESKTOP_APP.bat"
Write-Host ""
Write-Host "Keep the API and UI PowerShell windows open while using the app."
