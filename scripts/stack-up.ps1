[CmdletBinding()]
param(
  [switch]$Docker,
  [switch]$Local,
  [switch]$Build,
  [switch]$ResetDb
)

$ErrorActionPreference = "Stop"

function Get-RepoRoot {
  (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

function Has-Command([string]$Name) {
  return $null -ne (Get-Command $Name -ErrorAction SilentlyContinue)
}

$repoRoot = Get-RepoRoot
Set-Location $repoRoot

if (-not $Docker -and -not $Local) {
  if (Has-Command "docker") { $Docker = $true } else { $Local = $true }
}

if ($Docker) {
  if (-not (Has-Command "docker")) { throw "docker not found. Install Docker Desktop first, or run with -Local." }

  $compose = Join-Path $repoRoot "infrastructure\\docker-compose.yml"
  if (-not (Test-Path -LiteralPath $compose)) { throw "Compose file not found: $compose" }

  if ($ResetDb) {
    docker compose -f $compose down -v
  }

  $args = @("compose", "-f", $compose, "up", "-d")
  if ($Build) { $args += "--build" }
  docker @args

  Write-Host ""
  Write-Host "Services are starting (Docker). Useful commands:"
  Write-Host ("- Status:  docker compose -f `"{0}`" ps" -f $compose)
  Write-Host ("- Logs:    docker compose -f `"{0}`" logs -f mysql" -f $compose)
  Write-Host ""
  Write-Host "Ports:"
  Write-Host "- Auth:      http://localhost:8004"
  Write-Host "- Orders:    http://localhost:8001"
  Write-Host "- Inventory: http://localhost:8002"
  Write-Host "- Payment:   http://localhost:8003"
  Write-Host "- Analytics: http://localhost:8101"
  Write-Host "- Route:     http://localhost:8102"
  Write-Host "- IoT:       http://localhost:8103"
  exit 0
}

if ($Local) {
  & (Join-Path $repoRoot "scripts\\dev-up.ps1") -Build:$Build
  exit 0
}
