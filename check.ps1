$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
py -3 -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Push-Location backend/security-baseline
try { py -3 -m unittest discover -s tests -v; if ($LASTEXITCODE -ne 0) { throw 'Security tests failed' } } finally { Pop-Location }
if (Get-Command tsc -ErrorAction SilentlyContinue) { tsc -p frontend; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } } else { Write-Host 'TypeScript check skipped: tsc not installed' }
