param(
  # Docker 侧（主库）
  [string]$DockerMySqlContainer = "infrastructure-mysql-1",
  [string]$DockerRootPassword = "1234",
  [string]$Database = "yszc",

  # 本机侧（从库）
  [string]$LocalHost = "host.docker.internal",
  [int]$LocalPort = 3306,
  [string]$LocalUser = "root",
  [string]$LocalPassword = "",

  # 复制账号（在主库创建）
  [string]$ReplUser = "repl",
  [string]$ReplPassword = "replpass",

  # 是否先清空本机库（强烈建议首次开启复制时使用）
  [switch]$DropAndRecreateLocalDb
)

$ErrorActionPreference = "Stop"

function Assert-Docker {
  docker version *> $null
}

function Assert-ContainerRunning {
  param([string]$Name)
  $running = docker ps --format "{{.Names}}" | Select-String -SimpleMatch $Name
  if (-not $running) { throw "未找到正在运行的容器：$Name" }
}

function Invoke-LocalSql {
  param([string]$Sql)
  # 用 mysql:8.0 镜像作为客户端连接本机，避免依赖本机安装 mysql 客户端
  docker run --rm mysql:8.0 mysql `
    -h$LocalHost -P$LocalPort -u$LocalUser --password=$LocalPassword `
    --default-character-set=utf8mb4 -e $Sql
}

function Invoke-LocalSqlIgnoreError {
  param([string]$Sql)
  try { Invoke-LocalSql -Sql $Sql *> $null } catch { }
}

Assert-Docker
Assert-ContainerRunning -Name $DockerMySqlContainer

Write-Host "主库（Docker）：$DockerMySqlContainer / DB=$Database"
Write-Host "从库（本机）：$LocalHost:$LocalPort / DB=$Database"

Write-Host "`n[1/5] 在 Docker 主库创建复制账号：$ReplUser"
docker exec $DockerMySqlContainer mysql -uroot --password=$DockerRootPassword -e `
  "CREATE USER IF NOT EXISTS '$ReplUser'@'%' IDENTIFIED WITH mysql_native_password BY '$ReplPassword';
   GRANT REPLICATION SLAVE, REPLICATION CLIENT ON *.* TO '$ReplUser'@'%';
   FLUSH PRIVILEGES;"

Write-Host "`n[2/5]（可选）重建本机数据库：$Database"
if ($DropAndRecreateLocalDb) {
  Invoke-LocalSql -Sql "DROP DATABASE IF EXISTS \`$Database\`; CREATE DATABASE \`$Database\` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;" *> $null
} else {
  Invoke-LocalSql -Sql "CREATE DATABASE IF NOT EXISTS \`$Database\` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;" *> $null
}

Write-Host "`n[3/5] 导出 Docker 主库快照（包含 binlog 坐标）并导入本机"
$tmp = Join-Path $env:TEMP ("lacc_dump_{0:yyyyMMdd_HHmmss}.sql" -f (Get-Date))
docker exec $DockerMySqlContainer mysqldump -uroot --password=$DockerRootPassword `
  --single-transaction --routines --events --triggers --set-gtid-purged=OFF `
  --master-data=2 $Database `
  > $tmp

$dumpHead = Get-Content -Path $tmp -TotalCount 200
$changeLine =
  ($dumpHead | Where-Object { $_ -match "CHANGE MASTER TO" } | Select-Object -First 1) ??
  ($dumpHead | Where-Object { $_ -match "CHANGE REPLICATION SOURCE TO" } | Select-Object -First 1)

if (-not $changeLine) {
  throw "未在 dump 中找到 binlog 坐标（CHANGE MASTER/CHANGE REPLICATION SOURCE）。请检查 mysqldump 输出：$tmp"
}

# 兼容注释行：-- CHANGE MASTER TO MASTER_LOG_FILE='xxx', MASTER_LOG_POS=yyy;
if ($changeLine -match "MASTER_LOG_FILE='([^']+)'.*MASTER_LOG_POS=([0-9]+)") {
  $logFile = $matches[1]
  $logPos = [int]$matches[2]
} elseif ($changeLine -match "SOURCE_LOG_FILE='([^']+)'.*SOURCE_LOG_POS=([0-9]+)") {
  $logFile = $matches[1]
  $logPos = [int]$matches[2]
} else {
  throw "解析 binlog 坐标失败：$changeLine"
}

Write-Host "解析到主库坐标：File=$logFile, Pos=$logPos"

Get-Content -Path $tmp -Raw | docker run --rm -i mysql:8.0 mysql `
  -h$LocalHost -P$LocalPort -u$LocalUser --password=$LocalPassword `
  --default-character-set=utf8mb4 $Database

Write-Host "`n[4/5] 设置本机从库 server_id（避免与主库冲突）"
Invoke-LocalSqlIgnoreError -Sql "SET GLOBAL server_id = 2;"
Invoke-LocalSqlIgnoreError -Sql "SET PERSIST server_id = 2;"

Write-Host "`n[5/5] 配置并启动复制（本机从库 -> 连接 Docker 主库 127.0.0.1:3307）"
# 先尝试 MySQL 8 语法
$sql8 = @"
STOP REPLICA;
RESET REPLICA ALL;
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='127.0.0.1',
  SOURCE_PORT=3307,
  SOURCE_USER='$ReplUser',
  SOURCE_PASSWORD='$ReplPassword',
  SOURCE_LOG_FILE='$logFile',
  SOURCE_LOG_POS=$logPos;
START REPLICA;
SHOW REPLICA STATUS\\G
"@

try {
  Invoke-LocalSql -Sql $sql8
} catch {
  Write-Host "MySQL 8 复制命令执行失败，尝试兼容旧语法（MASTER/SLAVE）..."
  $sql57 = @"
STOP SLAVE;
RESET SLAVE ALL;
CHANGE MASTER TO
  MASTER_HOST='127.0.0.1',
  MASTER_PORT=3307,
  MASTER_USER='$ReplUser',
  MASTER_PASSWORD='$ReplPassword',
  MASTER_LOG_FILE='$logFile',
  MASTER_LOG_POS=$logPos;
START SLAVE;
SHOW SLAVE STATUS\\G
"@
  Invoke-LocalSql -Sql $sql57
}

Write-Host "`n完成：已建立 Docker(MySQL:3307) -> 本机(MySQL:3306) 的单向实时复制。"
Write-Host "建议把本机从库设为只读：SET GLOBAL read_only=ON; SET GLOBAL super_read_only=ON;"
Write-Host "如需长期生效，请在本机 MySQL 配置文件中设置 server_id=2，并重启服务。"
