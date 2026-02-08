[CmdletBinding(SupportsShouldProcess = $true)]
param(
  [switch]$Force
)

$ErrorActionPreference = "Stop"

function Get-RepoRoot {
  return (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

$repoRoot = Get-RepoRoot
$pidDir = Join-Path $repoRoot ".run\\dev\\pids"

if (-not (Test-Path -LiteralPath $pidDir)) {
  Write-Host "No pid dir: $pidDir"
  exit 0
}

$pidFiles = Get-ChildItem -LiteralPath $pidDir -Filter "*.pid" -File | Sort-Object Name
if ($pidFiles.Count -eq 0) {
  Write-Host "No pid files under: $pidDir"
  exit 0
}

foreach ($pidFile in $pidFiles) {
  $name = [IO.Path]::GetFileNameWithoutExtension($pidFile.Name)
  $pidText = (Get-Content -LiteralPath $pidFile.FullName -ErrorAction SilentlyContinue | Select-Object -First 1)
  if ([string]::IsNullOrWhiteSpace($pidText)) { continue }
  $pid = 0
  if (-not [int]::TryParse($pidText, [ref]$pid)) { continue }

  $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
  if ($null -eq $proc) {
    Remove-Item -LiteralPath $pidFile.FullName -Force -ErrorAction SilentlyContinue
    continue
  }

  $action = "Stop-Process"
  if ($Force) { $action = "Stop-Process -Force" }
  if ($PSCmdlet.ShouldProcess("$name (PID=$pid)", $action)) {
    if ($Force) {
      Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
    } else {
      Stop-Process -Id $pid -ErrorAction SilentlyContinue
    }
    Remove-Item -LiteralPath $pidFile.FullName -Force -ErrorAction SilentlyContinue
    Write-Host "Stopped $name (PID=$pid)"
  }
}
