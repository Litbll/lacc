param(
  [string]$DockerMySqlContainer = "infrastructure-mysql-1",
  [string]$DockerRootPassword = "1234",
  [string]$Database = "yszc",
  [string]$LocalHost = "host.docker.internal",
  [int]$LocalPort = 3306,
  [string]$LocalUser = "root",
  [string]$LocalPassword = "1234",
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

Write-Host "准备从 Docker MySQL 导出：$DockerMySqlContainer/$Database"
Write-Host "准备导入到本机 MySQL：$LocalHost:$LocalPort/$Database（用户：$LocalUser）"

if ($DropAndRecreate) {
  Write-Host "将会先删除并重建本机数据库：$Database"
  $createSql = "DROP DATABASE IF EXISTS `$Database; CREATE DATABASE `$Database DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
  docker run --rm mysql:8.0 `
    mysql -h$LocalHost -P$LocalPort -u$LocalUser --password=$LocalPassword --default-character-set=utf8mb4 -e $createSql *> $null
}

# 不依赖本机 mysql 客户端：用 docker exec 导出，再用 mysql:8.0 镜像作为客户端导入本机
docker exec $DockerMySqlContainer mysqldump -uroot --password=$DockerRootPassword `
  --single-transaction --routines --events --triggers --set-gtid-purged=OFF $Database `
  | docker run --rm -i mysql:8.0 mysql -h$LocalHost -P$LocalPort -u$LocalUser --password=$LocalPassword --default-character-set=utf8mb4 $Database

Write-Host "同步完成（Docker -> 本机）。"
