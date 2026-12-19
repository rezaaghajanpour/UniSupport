$ErrorActionPreference = 'Continue'
Write-Host 'UniSupport environment check (read-only)'
foreach ($cmd in @('wsl','docker','git','code')) {
 if (Get-Command $cmd -ErrorAction SilentlyContinue) { Write-Host "$cmd : FOUND" } else { Write-Host "$cmd : NOT FOUND" }
}
if (Get-Command wsl -ErrorAction SilentlyContinue) { wsl --status; wsl -l -v }
if (Get-Command docker -ErrorAction SilentlyContinue) { docker --version; docker compose version; docker info --format '{{.ServerVersion}}' }
if (Get-Command git -ErrorAction SilentlyContinue) { git --version }
Write-Host 'Review output before sharing. No installation or configuration changes performed.'
