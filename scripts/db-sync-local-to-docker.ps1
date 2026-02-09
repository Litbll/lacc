param(
  [string]$DockerMySqlContainer = "infrastructure-mysql-1",
  [string]$DockerRootPassword = "1234",
  [string]$Database = "yszc",
  [string]$LocalHost = "host.docker.internal",
  [int]$LocalPort = 3306,
  [string]$LocalUser = "root",
  [string]$LocalPassword = "",
  [switch]$DropAndRecreate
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

Assert-Docker
Assert-ContainerRunning -Name $DockerMySqlContainer

Write-Host "准备从本机 MySQL 导出：$LocalHost:$LocalPort/$Database（用户：$LocalUser）"
Write-Host "准备导入到 Docker MySQL：$DockerMySqlContainer/$Database"

if ($DropAndRecreate) {
  Write-Host "将会先删除并重建 Docker 数据库：$Database"
  docker exec $DockerMySqlContainer mysql -uroot --password=$DockerRootPassword -e `
    "DROP DATABASE IF EXISTS \`$Database\`; CREATE DATABASE \`$Database\` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
}

# 不依赖本机 mysql 客户端：用 mysql:8.0 镜像作为客户端从本机导出，再导入到 docker 容器
docker run --rm -i mysql:8.0 mysqldump -h$LocalHost -P$LocalPort -u$LocalUser --password=$LocalPassword `
  --single-transaction --routines --events --triggers --set-gtid-purged=OFF $Database `
  | docker exec -i $DockerMySqlContainer mysql -uroot --password=$DockerRootPassword --default-character-set=utf8mb4 $Database

Write-Host "同步完成（本机 -> Docker）。"
