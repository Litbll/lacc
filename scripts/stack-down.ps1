[CmdletBinding()]
param(
  [switch]$Docker,
  [switch]$Local,
  [switch]$Volumes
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
  if ($Volumes) {
    docker compose -f $compose down -v
  } else {
    docker compose -f $compose down
  }
  exit 0
}

if ($Local) {
  & (Join-Path $repoRoot "scripts\\dev-down.ps1")
  exit 0
}
