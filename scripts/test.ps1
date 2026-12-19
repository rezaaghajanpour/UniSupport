$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Invoke-Docker { & docker @args; if ($LASTEXITCODE -ne 0) { throw "Docker command failed: $args" } }
Invoke-Docker compose exec -T backend python manage.py makemigrations --check --dry-run
Invoke-Docker compose exec -T backend python manage.py test
Invoke-Docker compose run --rm --no-deps --user root frontend npm run build
Invoke-Docker compose exec -T frontend npm test
