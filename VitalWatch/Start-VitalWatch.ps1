$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".env")) {
    throw "Missing .env file. Copy .env.example to .env and set the database credentials."
}

Write-Host "Checking Python dependencies..." -ForegroundColor Cyan
py -c "import dotenv, mysql.connector, pymongo" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing project dependencies..." -ForegroundColor Yellow
    py -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
}

Write-Host "Starting VitalWatch databases..." -ForegroundColor Cyan
docker compose up -d --wait
if ($LASTEXITCODE -ne 0) { throw "Docker Compose could not start the databases." }
docker compose ps

Write-Host "Starting VitalWatch application..." -ForegroundColor Green
py MainModule.py
