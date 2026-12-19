$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .env)) { throw 'Copy .env.example to .env and change the password first.' }
if ((Get-Content .env -Raw) -match 'replace_with_local_random_password') { throw 'Change the example password.' }
docker compose -p unisupport-phase04 up -d --wait
if ($LASTEXITCODE -ne 0) { throw 'Database startup failed' }
docker compose -p unisupport-phase04 exec -T db psql -X -v ON_ERROR_STOP=1 -U unisupport -d unisupport_design -f /design/schema.sql
if ($LASTEXITCODE -ne 0) { throw 'Schema failed or already installed; do not reset existing data.' }
docker compose -p unisupport-phase04 exec -T db psql -X -v ON_ERROR_STOP=1 -U unisupport -d unisupport_design -f /design/smoke.sql
if ($LASTEXITCODE -ne 0) { throw 'Smoke test failed' }
Write-Output 'Schema and smoke test passed.'
