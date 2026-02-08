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

### 1) 启动全套（首次建议重置数据库）
在仓库根目录执行：

```powershell
cd E:\low-altitude-cold-chain

# 首次/改库名/改表结构时建议清理数据卷
docker compose -f .\infrastructure\docker-compose.yml down -v

# 拉镜像 + 构建本地镜像 + 后台启动
docker compose -f .\infrastructure\docker-compose.yml up -d --build
```

### 1.1) 停止/重启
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

数据库：`yszc`（root 密码：`1234`）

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

### 2) 端口冲突（MySQL 3306 / 网关 8080 等）
- MySQL：Compose 使用 `3307->3306`，宿主机连库用 `127.0.0.1:3307`
- 其它端口冲突：改 `infrastructure/docker-compose.yml` 对应服务的 `ports` 映射即可

### 3) npm 在 PowerShell 报 “running scripts is disabled”
优先用 `npm.cmd`；或放开当前用户的执行策略：
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
