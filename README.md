# 低空冷链物流平台（后端 + 管理后台 + 小程序）

本仓库实现了与 `低空冷链物流平台_实现方案.md` 对齐的系统。默认提供一套可本地运行的 Docker 编排，并包含：
- 后端 API（FastAPI 单体：`api-backend`，用于快速联调）
- Java/Python 微服务骨架（用于后续拆分与演进）
- 管理端（Vue 3 + Vite）
- 小程序端（uni-app）

相关文档：
- `低空冷链物流平台_实现方案.md`
- `Java_Python混合开发分配方案.md`
- `实施方案_模块化开发.md`
- `功能实现差距分析.md`

---

## 目录结构

- `infrastructure/`：Docker Compose 编排（MySQL/Redis/Kafka/MQTT + 服务）
- `legacy-app/`：FastAPI 单体实现（MVP 联调主入口）
- `services/`：Java/Python 微服务（Spring Boot / FastAPI）
- `frontend/admin-web/`：管理端（Vue3）
- `frontend/consumer-uniapp/`：小程序端（uni-app）

---

## 快速开始（推荐：Docker 一键启动）

### 0) 前置依赖
- Docker Desktop（Windows）：能运行 `docker run --rm hello-world`

---

## Docker Desktop 安装与配置（Windows 10/11）

> 如果你已经能正常运行 `docker version` / `docker run --rm hello-world`，可以跳过本节。

### 1) 系统要求与准备
- 建议 Windows 11 / Windows 10 22H2
- BIOS 开启虚拟化（Intel VT-x / AMD-V）
- 需要 WSL2（Docker Desktop 默认使用 WSL2 引擎）

### 2) 安装 WSL2（管理员 PowerShell）
```powershell
wsl --install
wsl --update
wsl -l -v
```
看到 `VERSION 2` 即可。

如果你的系统没自动打开必要组件，可在“启用或关闭 Windows 功能”勾选：
- `虚拟机平台`
- `适用于 Linux 的 Windows 子系统`

### 3) 安装 Docker Desktop
1. 下载并安装 Docker Desktop（默认选项即可）
2. 首次启动后，打开 Settings：
   - `General`：勾选 `Use the WSL 2 based engine`
   - `Resources`：按机器情况设置 CPU/内存（建议至少 4C/8G）
   - `WSL Integration`：开启你常用的发行版（一般默认即可）

### 4) 验证安装是否成功
```powershell
docker version
docker compose version
docker run --rm hello-world
```

如果拉取镜像很慢：通常是网络/代理/证书导致，优先检查公司代理、VPN、杀软 HTTPS 拦截，必要时在 Docker Desktop 配置代理或切换网络环境。

### 1) 启动全套（首次建议重置数据库）
在仓库根目录执行：

```powershell
cd E:\low-altitude-cold-chain

# 首次/改库名/改表结构时建议清理数据卷
docker compose -f .\infrastructure\docker-compose.yml down -v

# 拉镜像 + 构建本地镜像 + 后台启动
docker compose -f .\infrastructure\docker-compose.yml up -d --build
```

说明：
- 本项目数据库初始化来自 `db/schema.mysql.sql`；当你拉取最新代码新增了表（例如：员工/角色权限/RBAC）时，推荐执行一次 `down -v` 重新初始化。

### 1.1) 停止/重启
> 推荐使用 `docker compose down` 来停止整套服务（会按 compose 编排一起停）。

停止并删除容器（保留数据库等数据卷）：
```powershell
docker compose -f .\infrastructure\docker-compose.yml down
```

停止并同时删除数据卷（会清空 MySQL 数据，慎用）：
```powershell
docker compose -f .\infrastructure\docker-compose.yml down -v
```

只停止不删容器（下次可 `start` 继续）：
```powershell
docker compose -f .\infrastructure\docker-compose.yml stop
docker compose -f .\infrastructure\docker-compose.yml start
```

查看状态：
```powershell
docker compose -f .\infrastructure\docker-compose.yml ps
```

查看日志（排错常用）：
```powershell
docker compose -f .\infrastructure\docker-compose.yml logs -f mysql
docker compose -f .\infrastructure\docker-compose.yml logs -f api-backend
```

### 1.2) 在 Docker Desktop 里停止（可视化）
1. 打开 Docker Desktop
2. 进入 `Containers`
3. 找到本项目对应的 compose stack（通常名称类似 `infrastructure` 或仓库名）
4. 点击 `Stop` 停止；需要清理时可 `Delete`（注意：删除不一定会删除数据卷，是否清库以 `down -v` 为准）

### 2) 访问地址（宿主机端口）

**后端（联调主入口）**
- API：`http://localhost:8000`
- Docs：`http://localhost:8000/docs`
- Health：`http://localhost:8000/api/v1/health`

**微服务（可选/用于演进）**
| 服务 | 端口 | 健康检查 |
|---|---:|---|
| gateway-service | 8080 | `http://localhost:8080/health` |
| auth-service | 8004 | `http://localhost:8004/health` |
| order-service | 8001 | `http://localhost:8001/health` |
| inventory-service | 8002 | `http://localhost:8002/health` |
| payment-service | 8003 | `http://localhost:8003/health` |
| analytics-service-python | 8101 | `http://localhost:8101/health` |
| route-service-python | 8102 | `http://localhost:8102/health` |
| iot-service-python | 8103 | `http://localhost:8103/health` |

**基础设施**
| 组件 | 端口 | 说明 |
|---|---:|---|
| MySQL | 3307 | 宿主机连接端口（容器内仍为 3306） |
| Redis | 6379 |  |
| Kafka | 9092/29092 |  |
| MQTT | 1883 |  |
| MinIO | 9000/9001 | 9000=对象存储 API；9001=控制台 |

数据库：`yszc`（root 密码：`1234`）

对象存储（MinIO）：
- 控制台：http://localhost:9001（账号/密码见 `.env` 或默认 `minioadmin/minioadmin123`）
- 公共桶：`lacc-public`（商品图片匿名可读）
- 私有桶：`lacc-private`（用户头像私有，需后端预签名 URL）

---

## 启动管理端（Vue 3）

### 0) Node.js
建议 Node.js 18+（LTS）。

### 1) 确认后端已启动
先确认后端正常（返回 `ok`）：
```powershell
Invoke-RestMethod -Uri http://localhost:8000/api/v1/health
```

### 2) 启动管理端（开发模式）
```powershell
cd E:\low-altitude-cold-chain\frontend\admin-web

# 如果 PowerShell 禁止执行 npm.ps1，请用 npm.cmd
npm.cmd install
npm.cmd run dev
```

打开：`http://localhost:5173`

登录账号（初始化于 `db/schema.mysql.sql`）：
- 用户名：`admin`
- 密码：`123456`

说明：
- 管理端通过 `frontend/admin-web/vite.config.ts` 将 `/api/*`、`/ws/*` 代理到 `http://localhost:8000`，无需额外配置环境变量。
- 商品管理支持：新建/编辑/删除，以及 CSV 导入/导出（导入对话框内可下载模板）。

---

## 组织与权限（员工/消费者/角色/部门）

管理端已内置基础的“像公司一样运转”的底座：
- 部门：市场部/采购部/财务部/配送管理部/仓储部/技术部（可自行新增）
- 员工账号：用于后台登录（管理员工、分配角色）
- 消费者账号：用于用户端登录/下单（可禁用、重置密码）
- 角色权限（RBAC）：给不同岗位配置可见页面与可操作能力的基础（后续市场/采购/财务/配送工作流都基于此）

管理端菜单入口：
- `员工管理` / `消费者管理` / `角色权限` / `部门管理`

---

## 地图 API（高德 AMap）配置

管理端的“订单热力/地图相关页面”使用高德 JS API。建议你使用自己的 Key：

1) 在 `frontend/admin-web` 下创建/修改 `.env.local`：
```ini
VITE_AMAP_KEY=你的Key
VITE_AMAP_SECURITY_JS_CODE=你的安全密钥
```

2) 重启前端 `npm.cmd run dev`。

说明：
- 本项目代码会优先读取上述环境变量；未配置时会使用仓库内的默认值（用于快速演示）。

---

## 启动小程序端（uni-app）

```powershell
cd E:\low-altitude-cold-chain\frontend\consumer-uniapp
npm.cmd install
npm.cmd run dev:mp-weixin
```

然后使用微信开发者工具打开 uni-app 输出目录（命令行会提示，通常在 `dist/dev/mp-weixin`）。

---

## 本机不装 Docker（可选）

如果你想在本机直接启动服务（需要本机 MySQL、JDK、Maven、Python）：  
```powershell
cd E:\low-altitude-cold-chain
.\scripts\dev-up.ps1 -Build
```

---

## 常见问题

### 1) Docker 构建时 pip/Maven 拉依赖失败
本仓库已在 Docker 构建中配置镜像以提高稳定性：
- Python：清华 PyPI 镜像
- Maven：腾讯 Maven Public 镜像

仍失败时通常是网络/代理/证书拦截导致，可尝试：
```powershell
docker compose -f .\infrastructure\docker-compose.yml build --no-cache
```

### 1.1) 拉取基础镜像失败（Docker Hub `EOF` / `failed to resolve source metadata`）
如果你在构建 Java 服务时看到类似报错：
`maven:3.9-eclipse-temurin-21 ... Head https://registry-1.docker.io/... EOF`

优先按下面顺序排查：
1) 先手动拉一次镜像验证网络是否稳定：
```powershell
docker pull maven:3.9-eclipse-temurin-21
docker pull eclipse-temurin:21-jre
```
2) 检查公司代理/VPN/杀软 HTTPS 扫描（常见会导致 TLS 被中断 → EOF）。
3) 配置镜像加速（Windows Docker Desktop）：
   - 打开 Docker Desktop → Settings → `Docker Engine`
   - 在 JSON 里加入 `registry-mirrors`（示例）：
```json
{
  "registry-mirrors": [
    "https://mirror.ccs.tencentyun.com",
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com"
  ]
}
```
   - Apply & Restart 后重试构建。

临时绕过（先跑通主后端联调）：
```powershell
docker compose -f .\infrastructure\docker-compose.yml up -d --build mysql redis api-backend
```

### 2) 端口冲突（MySQL 3306 / 网关 8080 等）
- MySQL：Compose 使用 `3307->3306`，宿主机连库用 `127.0.0.1:3307`
- 其它端口冲突：改 `infrastructure/docker-compose.yml` 对应服务的 `ports` 映射即可

### 3) npm 在 PowerShell 报 “running scripts is disabled”
优先用 `npm.cmd`；或放开当前用户的执行策略：
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 4) 管理端页面“空白/白屏”
建议按顺序排查：
- 先按 `Ctrl + Shift + R` 强制刷新（清理缓存的 chunk）
- 暂时禁用浏览器插件（有些插件会注入脚本导致控制台出现 `$ is not defined` 等报错）
- 打开 DevTools → Console，看是否有真实的前端报错（若有，请把完整堆栈贴出来）

---

## 方案2：让 Docker 服务写入「本机 MySQL(3306)」

你当前在 Navicat 连接的是 `3306`（本机 MySQL），而默认 Compose 用的是容器 MySQL（宿主机端口 `3307`），所以会看不到小程序/后端注册记录。

本方案会把 **Docker 容器里的后端/微服务全部切换为连接本机 MySQL:3306**，这样 Navicat 的 `3306` 就能看到实时数据。

### 1) 准备本机 MySQL（必须）
1. 确保本机 MySQL 服务已启动，并监听 `3306`
2. 建库 + 建账号（推荐不要用 root，避免权限/远程登录限制）

在本机 MySQL 执行（Navicat 新开查询即可）：
```sql
CREATE DATABASE IF NOT EXISTS yszc DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- 用 mysql_native_password 兼容更多驱动（尤其是 Python/旧驱动）
CREATE USER IF NOT EXISTS 'lacc'@'%' IDENTIFIED WITH mysql_native_password BY '1234';
GRANT ALL PRIVILEGES ON yszc.* TO 'lacc'@'%';
FLUSH PRIVILEGES;
```

> 如果你的 MySQL 配置了 `bind-address=127.0.0.1`，Docker 容器可能连不上。
> 需要在 MySQL 配置里把 `bind-address` 改为 `0.0.0.0` 或注释掉，然后重启 MySQL 服务。

### 2) 配置 Compose 连接到本机 MySQL
仓库根目录已提供示例：`.env.localdb.example`

1) 复制一份：
```powershell
cd E:\low-altitude-cold-chain
copy .\.env.localdb.example .\.env.localdb
```
2) 启动（指定 env-file）：
```powershell
docker compose --env-file .\.env.localdb -f .\infrastructure\docker-compose.yml up -d --build
```

### 3) 验证是否生效
1) 看容器里实际拿到的连接串（应包含 `@host.docker.internal:3306/yszc`）：
```powershell
docker exec infrastructure-api-backend-1 printenv DATABASE_URL
```

2) 在本机 MySQL 执行：
```sql
SELECT id,name,phone,created_at FROM users ORDER BY id DESC LIMIT 20;
```

### 4) Navicat 应该怎么连？
- 看“本机 MySQL”（方案2）：Host `127.0.0.1`，Port `3306`
- 看“容器 MySQL”（默认方案1）：Host `127.0.0.1`，Port `3307`

---

## Docker MySQL 与本机 MySQL 同步

先说明结论：**不要做双向实时同步**（会出现写冲突、数据漂移）。开发环境建议二选一：
- **只用 Docker MySQL（推荐）**：Navicat 直接连 `127.0.0.1:3307`
- **只用本机 MySQL**：走上面的“方案2”

如果你确实需要两边都保留一份数据，推荐用“定时快照同步”（稳定、易维护）。

### 方式1：定时快照同步（推荐）
仓库已提供脚本（只依赖 Docker，不要求安装 mysql 客户端）：
- Docker → 本机：`scripts/db-sync-docker-to-local.ps1`
- 本机 → Docker：`scripts/db-sync-local-to-docker.ps1`

示例（把 Docker 的 `yszc` 同步到本机 `3306`，并重建本机数据库）：
```powershell
cd E:\low-altitude-cold-chain
.\scripts\db-sync-docker-to-local.ps1 -LocalPort 3306 -LocalUser root -LocalPassword 你的本机密码 -DropAndRecreate
```

反向同步（把本机同步回 Docker）：
```powershell
cd E:\low-altitude-cold-chain
.\scripts\db-sync-local-to-docker.ps1 -LocalPort 3306 -LocalUser root -LocalPassword 你的本机密码 -DropAndRecreate
```

> 建议只保留一个方向作为“主库”，另一边当作备份/只读副本。

### 方式2：实时同步（主从复制，可选，复杂）
如果你想“Docker MySQL 写入后，本机 MySQL 自动跟随”，可以做 **Docker=主库 → 本机=从库** 的复制。
这需要开启 binlog、配置 server-id、创建复制账号，并在本机 MySQL 上执行 `CHANGE REPLICATION SOURCE TO ...`。

下面给一份“Docker=主库 → 本机=从库”的最小可用步骤（单向实时同步）。

前提：
- Docker MySQL 宿主机端口是 `3307`（默认 Compose 即是）
- 本机 MySQL 端口是 `3306`
- **只允许写 Docker**，本机作为只读副本（避免冲突）

1) 先做一次全量对齐（Docker -> 本机）
```powershell
cd E:\low-altitude-cold-chain
.\scripts\db-sync-docker-to-local.ps1 -LocalPort 3306 -LocalUser root -LocalPassword 你的本机密码 -DropAndRecreate
```

2) 在 Docker 主库创建复制账号（只需一次）
```powershell
docker exec infrastructure-mysql-1 mysql -uroot -p1234 -e "CREATE USER IF NOT EXISTS 'repl'@'%' IDENTIFIED WITH mysql_native_password BY 'replpass'; GRANT REPLICATION SLAVE, REPLICATION CLIENT ON *.* TO 'repl'@'%'; FLUSH PRIVILEGES;"
```

3) 记录主库 binlog 坐标
```powershell
docker exec infrastructure-mysql-1 mysql -uroot -p1234 -e "SHOW MASTER STATUS;"
```
你会拿到 `File` 和 `Position`，例如：`binlog.000003` / `3761`（以你当前输出为准）。

4) 在本机 MySQL 设置唯一的 `server_id`（如果你从未配过，强烈建议执行）
```sql
SET PERSIST server_id = 2;
```
然后重启本机 MySQL 服务（Windows 服务里重启即可）。

5) 在本机 MySQL 配置从库（把第 3 步的 File/Position 填进去）
```sql
STOP REPLICA;
RESET REPLICA ALL;

CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='127.0.0.1',
  SOURCE_PORT=3307,
  SOURCE_USER='repl',
  SOURCE_PASSWORD='replpass',
  SOURCE_LOG_FILE='binlog.000003',
  SOURCE_LOG_POS=3761;

START REPLICA;
SHOW REPLICA STATUS\\G
```

6) 建议把本机从库设为只读（避免误操作写入本机导致分叉）
```sql
SET GLOBAL read_only = ON;
SET GLOBAL super_read_only = ON;
```

验证点：
- `SHOW REPLICA STATUS\\G` 中 `Replica_IO_Running: Yes` 且 `Replica_SQL_Running: Yes`
- Docker 主库新增数据后，本机能自动出现

一键脚本（推荐，自动完成“全量对齐 + 启动复制”）：
```powershell
cd E:\low-altitude-cold-chain
.\scripts\setup-replication-docker-to-local.ps1 -LocalPort 3306 -LocalUser root -LocalPassword 你的本机密码 -DropAndRecreateLocalDb
```

---

## 商品图片/用户头像（MinIO）

本项目推荐把二进制文件放到 MinIO，对应关系落库到 MySQL：
- 商品图片：**公开访问**（MinIO 公共桶），`products.image_url` 保存公开 URL
- 用户头像：**私有访问**（MinIO 私有桶），`user_profiles.avatar_object_key` 保存 objectKey，展示时后端返回预签名 URL

### 1) 初始化/迁移
如果你是全新初始化（`docker compose down -v` 后再 `up`），会自动建表。

如果你已有数据库不想重建，执行增量迁移：
- `db/migrations/20260209_user_profiles.sql`

### 2) 后端接口
- 管理端上传商品图片（需要管理员 Token）：
  - `POST /api/v1/files/public-image`（multipart，字段名 `image`）→ 返回 `{ url }`
- 用户上传头像（需要用户 Token）：
  - `POST /api/v1/files/avatar`（multipart，字段名 `image`）
  - `GET /api/v1/files/avatar/url` → 返回 `{ url }`（短期有效预签名）

### 3) 管理端商品图片如何用？
商品管理弹窗选择图片后，会上传到 MinIO 并自动回填 `image_url`（无需手填链接）。
