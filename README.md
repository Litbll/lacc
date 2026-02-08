# 低空冷链物流平台（后端 + 管理后台 UI）

本仓库实现了与 `低空冷链物流平台_实现方案.md` 对齐的 FastAPI 后端。
包含 MySQL 持久化、实时 WebSocket 更新、无人机遥测追踪、
路线规划，以及轻量级管理后台 UI。

## v2：Java + Python 混合微服务（按文档拆分）

根据 `Java_Python混合开发分配方案.md` 与 `实施方案_模块化开发.md`，仓库新增 `services/` 目录用于承载 Java/Python 微服务骨架，并提供 `docker-compose.yml` 一键编排（Kong 网关统一入口）。

启动（需要 Docker）：

```bash
docker compose -f infrastructure/docker-compose.yml up -d --build
```

也可以用脚本一键启动（自动选择 Docker / 本机模式）：

```powershell
.\scripts\stack-up.ps1 -Build
```

Java 服务一键构建（Maven）：

```bash
mvn -f services/pom.xml -DskipTests package
```

无 Docker 本地一键启动（需要本机 MySQL 已导入 `db/schema.mysql.sql`）：

```powershell
.\scripts\stack-up.ps1 -Local -Build
```

## 快速开始

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
mysql -u root -p < db/schema.mysql.sql
python main.py
```

API: `http://localhost:8000`
Docs: `http://localhost:8000/docs`
Legacy Admin UI: `http://localhost:8000/admin`

## 管理端（Vue 3）

开发模式（推荐）：

```bash
cd admin-web
npm install
npm run dev
```

管理端默认通过 Vite 代理访问后端：`http://localhost:8000`。

## 数据库配置

本项目不在启动时自动建表/写入演示数据；请先导入 `db/schema.mysql.sql`（表结构 + 默认管理端账号 admin/123456），再在 `.env` 中设置连接字符串（参考 `.env.example`）。

```
DATABASE_URL=mysql+asyncmy://root:1234@127.0.0.1:3306/yszc
```

## 核心接口

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `GET /api/v1/admin/metrics`
- `GET /api/v1/alerts`
- `POST /api/v1/alerts/{id}/ack`
- `GET /api/v1/products/list`
- `GET /api/v1/products/{id}`
- `POST /api/v1/cart/add`
- `POST /api/v1/orders/create`
- `GET /api/v1/orders/{id}`
- `GET /api/v1/orders/{id}/tracking`
- `POST /api/v1/orders/{id}/dispatch`
- `POST /api/v1/orders/{id}/status`
- `POST /api/v1/orders/{id}/tracking`
- `GET /api/v1/appointments/available`
- `GET /api/v1/drones`
- `POST /api/v1/drones/{id}/telemetry`
- `WS  /ws/drones`
- `WS  /ws/orders`
- `WS  /ws/orders/{id}`

## 说明

- 数据均来自数据库；请自行导入基础数据（商品、无人机、用户等）。
- `GET /api/v1/appointments/available` 仅查询 `appointment_slots`，不会自动生成时段；请先插入时段数据。
- 可通过无人机遥测接口或 WebSocket 模拟实时更新。
