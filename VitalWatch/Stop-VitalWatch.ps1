$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
docker compose stop
Write-Host "VitalWatch containers stopped. Database volumes were preserved." -ForegroundColor Green
