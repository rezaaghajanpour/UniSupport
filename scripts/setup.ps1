$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Invoke-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw "Docker command failed: $args" } }
function New-Secret { $b = New-Object byte[] 48; $rng = [Security.Cryptography.RandomNumberGenerator]::Create(); try { $rng.GetBytes($b) } finally { $rng.Dispose() }; return [Convert]::ToBase64String($b) }
Invoke-Docker info --format '{{.ServerVersion}}'
Invoke-Docker compose version
if (-not (Test-Path .env)) {
  @('POSTGRES_DB=unisupport','POSTGRES_USER=unisupport',"POSTGRES_PASSWORD=$(New-Secret)","DJANGO_SECRET_KEY=$(New-Secret)") | Set-Content -Encoding ascii .env
}
Invoke-Docker compose up -d --build --wait
Invoke-Docker compose exec -T backend python manage.py migrate --noinput
Invoke-Docker compose exec -T backend python manage.py check
Invoke-RestMethod http://127.0.0.1:5173/health/ready/
Write-Host 'Open http://127.0.0.1:5173 (demo only)'
