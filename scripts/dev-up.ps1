[CmdletBinding(SupportsShouldProcess = $true)]
param(
  [switch]$Build,
  [switch]$SkipJava,
  [switch]$SkipPython,
  [string]$HostIp = "127.0.0.1",
  [string]$JdbcUrl = $env:LACC_JDBC_URL,
  [string]$DbUser = $env:LACC_DB_USER,
  [string]$DbPass = $env:LACC_DB_PASS,
  [string]$DatabaseUrl = $env:LACC_DATABASE_URL
)

$ErrorActionPreference = "Stop"

function Get-RepoRoot {
  (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}

function Ensure-Dir([string]$Path) {
  if (-not (Test-Path -LiteralPath $Path)) {
    New-Item -ItemType Directory -Path $Path | Out-Null
  }
}

function Get-FreePortOrWarn([int]$Port, [string]$Name) {
  try {
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -ne $listener) {
      Write-Warning ("{0} port {1} is already in use (PID={2})." -f $Name, $Port, $listener.OwningProcess)
    }
  } catch {
    # ignore on older systems
  }
}

function Start-LoggedCmdProcess(
  [string]$Name,
  [string]$WorkingDirectory,
  [string]$Command,
  [hashtable]$Env = @{}
) {
  $repoRoot = Get-RepoRoot
  $runDir = Join-Path $repoRoot ".run\\dev"
  $logDir = Join-Path $runDir "logs"
  $pidDir = Join-Path $runDir "pids"
  Ensure-Dir $runDir
  Ensure-Dir $logDir
  Ensure-Dir $pidDir

  $logPath = Join-Path $logDir ("{0}.log" -f $Name)
  $pidPath = Join-Path $pidDir ("{0}.pid" -f $Name)

  $envPrefix = ""
  foreach ($key in $Env.Keys) {
    $value = [string]$Env[$key]
    if ($null -eq $value) { continue }
    $envPrefix += "set `"$key=$value`" && "
  }

  $fullCmd = $envPrefix + $Command
  if (-not $PSCmdlet.ShouldProcess($Name, $fullCmd)) {
    return
  }

  $proc = Start-Process `
    -FilePath "cmd.exe" `
    -ArgumentList @("/c", $fullCmd) `
    -WorkingDirectory $WorkingDirectory `
    -NoNewWindow `
    -RedirectStandardOutput $logPath `
    -RedirectStandardError $logPath `
    -PassThru

  Set-Content -LiteralPath $pidPath -Value $proc.Id -Encoding ASCII
  Write-Host ("Started {0} (PID={1}) -> {2}" -f $Name, $proc.Id, $logPath)
}

$repoRoot = Get-RepoRoot
Set-Location $repoRoot

if ([string]::IsNullOrWhiteSpace($JdbcUrl)) {
  $JdbcUrl = ("jdbc:mysql://{0}:3306/yszc?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC" -f $HostIp)
}
if ([string]::IsNullOrWhiteSpace($DbUser)) { $DbUser = "root" }
if ([string]::IsNullOrWhiteSpace($DbPass)) { $DbPass = "root" }
if ([string]::IsNullOrWhiteSpace($DatabaseUrl)) {
  $DatabaseUrl = ("mysql+asyncmy://{0}:{1}@{2}:3306/yszc" -f $DbUser, $DbPass, $HostIp)
}

Write-Host ("Repo: {0}" -f $repoRoot)
Write-Host ("DB (JDBC): {0}" -f $JdbcUrl)
Write-Host ("DB (Py):   {0}" -f $DatabaseUrl)

try {
  $mysqlPort = 3306
  $mysqlReachable = Test-NetConnection -ComputerName $HostIp -Port $mysqlPort -WarningAction SilentlyContinue
  if (-not $mysqlReachable.TcpTestSucceeded) {
    Write-Warning ("MySQL {0}:{1} is not reachable. Java services may fail to start (import db/schema.mysql.sql first)." -f $HostIp, $mysqlPort)
  }
} catch {
  # ignore
}

if (-not $SkipJava) {
  $javaOk = $null -ne (Get-Command java -ErrorAction SilentlyContinue)
  $mvnOk = $null -ne (Get-Command mvn -ErrorAction SilentlyContinue)
  if (-not $javaOk) { throw "java not found. Install JDK and ensure it is on PATH." }
  if (-not $mvnOk) { throw "mvn not found. Install Maven and ensure it is on PATH." }

  $needsBuild = $Build
  $jarPaths = @{}
  $javaServices = @(
    @{ Name = "auth-service"; Dir = "services\\auth-service"; Port = 8004 },
    @{ Name = "order-service"; Dir = "services\\order-service"; Port = 8001 },
    @{ Name = "inventory-service"; Dir = "services\\inventory-service"; Port = 8002 },
    @{ Name = "payment-service"; Dir = "services\\payment-service"; Port = 8003 }
  )

  foreach ($svc in $javaServices) {
    $targetDir = Join-Path $repoRoot (Join-Path $svc.Dir "target")
    $jar = $null
    if (Test-Path -LiteralPath $targetDir) {
      $jar = Get-ChildItem -LiteralPath $targetDir -Filter "*.jar" |
        Where-Object { $_.Name -notlike "*.original" } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    }
    if ($null -eq $jar) { $needsBuild = $true }
    $jarPaths[$svc.Name] = $jar
  }

  if ($needsBuild) {
    Write-Host "Building Java services via Maven..."
    if ($PSCmdlet.ShouldProcess("mvn", "mvn -f services/pom.xml -DskipTests package")) {
      mvn -f services/pom.xml -DskipTests package
    }
    foreach ($svc in $javaServices) {
      $targetDir = Join-Path $repoRoot (Join-Path $svc.Dir "target")
      $jar = Get-ChildItem -LiteralPath $targetDir -Filter "*.jar" |
        Where-Object { $_.Name -notlike "*.original" } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
      if ($null -eq $jar) { throw ("Jar not found for {0} after build: {1}" -f $svc.Name, $targetDir) }
      $jarPaths[$svc.Name] = $jar
    }
  }

  foreach ($svc in $javaServices) {
    Get-FreePortOrWarn -Port $svc.Port -Name $svc.Name
    $jar = $jarPaths[$svc.Name]
    $env = @{
      SPRING_DATASOURCE_URL      = $JdbcUrl
      SPRING_DATASOURCE_USERNAME = $DbUser
      SPRING_DATASOURCE_PASSWORD = $DbPass
      SERVER_PORT               = [string]$svc.Port
    }
    if ($svc.Name -eq "order-service") {
      $env["ROUTE_SERVICE_BASE_URL"] = ("http://{0}:8102" -f $HostIp)
    }
    if ($svc.Name -eq "auth-service") {
      if (-not $env.ContainsKey("JWT_SECRET")) { $env["JWT_SECRET"] = $env:JWT_SECRET }
      if ([string]::IsNullOrWhiteSpace($env["JWT_SECRET"])) { $env["JWT_SECRET"] = "dev-secret" }
    }

    $cmd = "java -jar `"$($jar.FullName)`""
    Start-LoggedCmdProcess -Name $svc.Name -WorkingDirectory (Join-Path $repoRoot $svc.Dir) -Command $cmd -Env $env
  }
}

if (-not $SkipPython) {
  $pythonOk = $null -ne (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $pythonOk) { throw "python not found. Install Python and ensure it is on PATH." }

  $venvDir = Join-Path $repoRoot ".venv-services"
  $venvPython = Join-Path $venvDir "Scripts\python.exe"
  if (-not (Test-Path -LiteralPath $venvPython)) {
    Write-Host ("Creating Python venv: {0}" -f $venvDir)
    if ($PSCmdlet.ShouldProcess("python", "python -m venv .venv-services")) {
      python -m venv $venvDir
    }
  }
  if (-not (Test-Path -LiteralPath $venvPython)) {
    if ($WhatIfPreference) {
      Write-Host ("WhatIf: venv not created, skipping Python services (expected path: {0})" -f $venvPython)
      $SkipPython = $true
    } else {
    throw ("Python venv creation failed: {0}" -f $venvPython)
    }
  }

  if ($SkipPython) {
    Write-Host "Skipping Python services."
  } else {
    if ($PSCmdlet.ShouldProcess("pip", "pip install -U pip")) {
      & $venvPython -m pip install -U pip | Out-Null
    }

    $pyServices = @(
      @{ Name = "analytics-service-python"; Dir = "services\\analytics-service-python"; Port = 8101 },
      @{ Name = "route-service-python"; Dir = "services\\route-service-python"; Port = 8102 },
      @{ Name = "iot-service-python"; Dir = "services\\iot-service-python"; Port = 8103 }
    )

    foreach ($svc in $pyServices) {
      $req = Join-Path $repoRoot (Join-Path $svc.Dir "requirements.txt")
      if (Test-Path -LiteralPath $req) {
        if ($PSCmdlet.ShouldProcess($svc.Name, ("pip install -r {0}" -f $req))) {
          & $venvPython -m pip install -r $req | Out-Null
        }
      }
    }

    foreach ($svc in $pyServices) {
      Get-FreePortOrWarn -Port $svc.Port -Name $svc.Name
      $cmd = ("`"{0}`" -m uvicorn main:app --host {1} --port {2}" -f $venvPython, $HostIp, $svc.Port)
      Start-LoggedCmdProcess -Name $svc.Name -WorkingDirectory (Join-Path $repoRoot $svc.Dir) -Command $cmd -Env @{ DATABASE_URL = $DatabaseUrl }
    }
  }
}

Write-Host ""
Write-Host "Local endpoints:"
Write-Host ("- Auth:      http://{0}:8004/api/v1/auth/login" -f $HostIp)
Write-Host ("- Orders:    http://{0}:8001/api/v1/orders" -f $HostIp)
Write-Host ("- Inventory: http://{0}:8002/api/v1/inventory" -f $HostIp)
Write-Host ("- Payments:  http://{0}:8003/api/v1/payments/pay" -f $HostIp)
Write-Host ("- Analytics: http://{0}:8101/api/v1/analytics/kpi" -f $HostIp)
Write-Host ("- Routes:    http://{0}:8102/api/v1/routes/plan?order_ids=1" -f $HostIp)
Write-Host ("- IoT:       http://{0}:8103/api/v1/iot/drones/1/telemetry" -f $HostIp)
Write-Host ""
Write-Host ("Logs/PIDs: {0}\\.run\\dev\\logs  /  {0}\\.run\\dev\\pids" -f $repoRoot)
Write-Host "Stop all:  .\\scripts\\dev-down.ps1"
