$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m unittest discover -s tests -v }
elseif (Get-Command python -ErrorAction SilentlyContinue) { python -m unittest discover -s tests -v }
else { throw 'Python 3.11+ is required for these local tests.' }
if ($LASTEXITCODE -ne 0) { throw 'Security unit tests failed.' }
