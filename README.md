<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Vue%203-4FC08D?style=for-the-badge&logo=vuedotjs&logoColor=white" />
  <img src="https://img.shields.io/badge/Spring%20Boot-6DB33F?style=for-the-badge&logo=springboot&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" />
</p>

# 🚁 低空冷链物流平台

> 一个集 **无人机配送**、**冷链温控**、**实时追踪** 于一体的全栈物流平台。
> 前后端分离架构，开箱即用，Docker 一键启动。

---

## 📋 目录

- [✨ 项目亮点](#-项目亮点)
- [🏗️ 技术架构](#️-技术架构)
- [📂 目录结构](#-目录结构)
- [🚀 快速开始](#-快速开始)
- [🖥️ 启动管理后台](#️-启动管理后台)
- [🖼️ 图片存储](#️-图片存储minio)
- [👥 组织与权限](#-组织与权限rbac)
- [🗺️ 地图 API 配置](#️-地图-api-配置高德)
- [❓ 常见问题](#-常见问题)

---

## ✨ 项目亮点

| 功能 | 说明 |
|:---|:---|
| 🚁 **无人机调度** | 自动派单、航线规划、飞行模拟、实时遥测 |
| 🧊 **冷链温控** | 实时温湿度监控、温度异常自动告警 |
| 📦 **智能库存** | 下单即锁库存、20 分钟未付自动释放 |
| 📍 **实时追踪** | 地图可视化配送轨迹、ETA 预估 |
| 💳 **支付倒计时** | 下单弹出支付窗口、超时自动取消 |
| 👥 **RBAC 权限** | 部门/角色/员工/消费者，完整权限体系 |
| 📊 **数据看板** | 订单热力图、营收统计、配送分析 |

---

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────┐
│                     用户端                        │
│        首页 · 分类 · 购物车 · 订单 · 追踪            │
└────────────────────┬────────────────────────────┘
                     │ HTTP / WebSocket
┌────────────────────▼────────────────────────────┐
│              FastAPI 后端 (legacy-app)           │
│   认证 · 商品 · 订单 · 库存 · 支付 · 无人机           │
│   冷链监控 · 航线规划 · 实时推送                     │
└────┬───────────┬───────────┬────────────────────┘
     │           │           │
┌────▼───┐  ┌───▼────┐  ┌──▼──────┐
│ MySQL  │  │ Redis  │  │  MinIO  │
│ 业务库  │  │ 缓存    │  │ 对象存储  │ 
└────────┘  └────────┘  └─────────┘
```

### 技术栈一览

| 层级 | 技术 |
|:---|:---|
| **后端主服务** | Python 3.10+ · FastAPI · SQLAlchemy 2.0 · asyncmy |
| **微服务（可选）** | Java 21 · Spring Boot 3 · MyBatis-Plus |
| **管理后台** | Vue 3 · Vite · Element Plus · Pinia |
| **数据库** | MySQL 8.0 |
| **缓存 / 消息** | Redis · Kafka · MQTT |
| **对象存储** | MinIO (S3 兼容) |
| **容器化** | Docker · Docker Compose |

---

## 📂 目录结构

```
low-altitude-cold-chain/
├── 📁 .codebuddy/              # CodeBuddy 配置文件
├── 📁 app/                     # 后端核心 (FastAPI) - 原 legacy-app
│   ├── api/                    #   RESTful API 路由
│   ├── core/                   #   核心配置 (Config, Security, RBAC)
│   ├── db/                     #   数据库模型 (SQLAlchemy)
│   ├── services/               #   业务逻辑层
│   ├── realtime/               #   WebSocket 实时通信
│   ├── static/                 #   静态资源文件
│   ├── Dockerfile              #   后端镜像构建文件
│   └── main.py                 #   应用入口
├── 📁 db/                      # 数据库初始化
│   └── schema.mysql.sql        #   MySQL 初始化脚本
├── 📁 docs/                    # 项目文档
│   ├── ARCHITECTURE_HYBRID.md  #   混合架构说明
│   └── DEPLOY_*.md             #   部署文档
├── 📁 frontend/                # 前端工程
│   ├── admin-web/              #   管理后台 (Vue 3 + Vite + Element Plus)
│   └── consumer-app/           #   C端用户应用 (Vue 3 Mobile)
├── 📁 infrastructure/          # 基础设施编排
│   └── docker-compose.yml      #   Docker Compose 核心编排文件
├── 📁 scripts/                 # 运维辅助脚本
└── 📁 services/                # 微服务模块 (混合语言架构)
    ├── ☕ Java Services
    │   ├── auth-service/       #   认证服务
    │   ├── gateway-service/    #   API 网关 (Spring Cloud Gateway)
    │   ├── inventory-service/  #   库存服务
    │   ├── order-service/      #   订单服务
    │   └── payment-service/    #   支付服务
    └── 🐍 Python Services
        ├── analytics-service-python/ # 数据分析服务
        ├── iot-service-python/       # IoT 设备监控服务
        └── route-service-python/     # 航线规划服务
```

---

## 🚀 快速开始

### 前置条件

| 工具 | 版本要求 | 用途 |
|:---|:---|:---|
| Docker Desktop | 最新稳定版 | 容器化部署所有服务 |
| Node.js | 18+ LTS | 前端开发 |
| Python | 3.10+ | 后端开发（非 Docker 模式） |

---

### 第一步：安装 Docker Desktop（Windows）

> 💡 如果你已经能正常运行 `docker version`，可以跳过本节。

<details>
<summary>📖 点击展开 Docker 安装步骤</summary>

#### 1️⃣ 系统要求
- Windows 11 / Windows 10 22H2
- BIOS 开启虚拟化（Intel VT-x / AMD-V）

#### 2️⃣ 安装 WSL2

```powershell
# 管理员 PowerShell
wsl --install
wsl --update
wsl -l -v          # 看到 VERSION 2 即可
```

> 如果未自动开启，请在 **"启用或关闭 Windows 功能"** 中勾选：
> - ✅ 虚拟机平台
> - ✅ 适用于 Linux 的 Windows 子系统

#### 3️⃣ 安装 Docker Desktop

1. [下载 Docker Desktop](https://www.docker.com/products/docker-desktop/) 并安装
2. 首次启动后进入 **Settings**：
   - `General` → 勾选 **Use the WSL 2 based engine**
   - `Resources` → 建议至少 **4C / 8G**

#### 4️⃣ 验证安装

```powershell
docker version
docker compose version
docker run --rm hello-world    # 看到 Hello from Docker! 即成功
```

</details>

---

### 第二步：一键启动所有服务

```powershell
cd E:\low-altitude-cold-chain

# ⚠️ 首次启动 / 数据库有变动时，建议先清理数据卷
docker compose -f .\infrastructure\docker-compose.yml down -v

# 🚀 拉镜像 + 构建 + 后台启动
docker compose -f .\infrastructure\docker-compose.yml up -d --build
```

> 💡 **提示**：首次构建需要下载依赖，可能需要 5~10 分钟。后续启动会很快。

---

### 第三步：验证服务是否正常

打开浏览器访问：

| 地址 | 说明 |
|:---|:---|
| http://localhost:8000/docs | 📄 API 文档（Swagger UI） |
| http://localhost:8000/api/v1/health | ❤️ 健康检查 |
| http://localhost:5173 | 📊 管理后台（需先启动前端） |

---

### 服务端口总览

<details>
<summary>📋 点击查看完整端口列表</summary>

#### 后端服务

| 服务 | 端口 | 健康检查 |
|:---|---:|:---|
| **FastAPI 主服务** | `8000` | http://localhost:8000/api/v1/health |
| gateway-service | `8080` | http://localhost:8080/health |
| auth-service | `8004` | http://localhost:8004/health |
| order-service | `8001` | http://localhost:8001/health |
| inventory-service | `8002` | http://localhost:8002/health |
| payment-service | `8003` | http://localhost:8003/health |
| analytics-service | `8101` | http://localhost:8101/health |
| route-service | `8102` | http://localhost:8102/health |
| iot-service | `8103` | http://localhost:8103/health |

#### 基础设施

| 组件 | 端口 | 说明 |
|:---|---:|:---|
| MySQL | `3307` | 宿主机连接端口（容器内 3306） |
| Redis | `6379` | — |
| Kafka | `9092` / `29092` | — |
| MQTT | `1883` | — |
| MinIO API | `9000` | 对象存储接口 |
| MinIO 控制台 | `9001` | Web 管理界面 |

</details>

---

### 常用 Docker 操作

```powershell
# 🛑 停止服务（保留数据）
docker compose -f .\infrastructure\docker-compose.yml down

# 🗑️ 停止并清空数据（慎用！会重置数据库）
docker compose -f .\infrastructure\docker-compose.yml down -v

# 🔄 重启服务
docker compose -f .\infrastructure\docker-compose.yml stop
docker compose -f .\infrastructure\docker-compose.yml start

# 📋 查看运行状态
docker compose -f .\infrastructure\docker-compose.yml ps

# 📜 查看日志（排错必备）
docker compose -f .\infrastructure\docker-compose.yml logs -f api-backend
docker compose -f .\infrastructure\docker-compose.yml logs -f mysql
```

---

## 🖥️ 启动管理后台

```powershell
# 1️⃣ 确认后端已启动
Invoke-RestMethod -Uri http://localhost:8000/api/v1/health
# 返回 ok 即正常

# 2️⃣ 安装依赖 & 启动开发服务器
cd E:\low-altitude-cold-chain\frontend\admin-web
npm.cmd install
npm.cmd run dev
```

打开 http://localhost:5173 即可访问管理后台。

### 默认账号

| 角色 | 用户名 | 密码 |
|:---|:---|:---|
| 管理员 | `admin` | `123456` |

> 💡 管理端通过 `vite.config.ts` 自动代理 `/api/*`、`/ws/*` 到后端，无需额外配置。

---

## � 启动用户端小程序（UniApp）

本项目用户端使用 **UniApp (Vue 3)** 开发，支持编译为微信小程序。

```powershell
# 1️⃣ 进入用户端目录
cd E:\low-altitude-cold-chain\frontend\consumer-app

# 2️⃣ 安装依赖
npm.cmd install

# 3️⃣ 编译为微信小程序（持续监听模式）
npm.cmd run dev:mp-weixin
```

### 微信开发者工具配置

1.  打开 **微信开发者工具**。
2.  点击 **导入项目**。
3.  选择目录：`E:\low-altitude-cold-chain\frontend\consumer-app\dist\dev\mp-weixin`。
4.  AppID 使用您的测试号或正式号。
5.  在开发者工具中：`详情` -> `本地设置` -> 勾选 **不校验合法域名、web-view（业务域名）、TLS版本以及HTTPS证书**。

> 💡 **提示**：如果需要预览 H5 版本，可以执行 `npm run dev:h5`。

---

## �🖼️ 图片存储（MinIO）

本项目使用 **MinIO**（S3 兼容）管理图片：

```
┌────────────┐     ┌────────────┐     ┌────────────┐
│  管理后台   │────▶│   MinIO    │◀────│   用户端   │
│  上传商品图  │     │ lacc-public│     │  显示商品图  │
│  上传头像   │     │ lacc-private│    │  获取头像   │
└────────────┘     └────────────┘     └────────────┘
```

| 类型 | MinIO 桶 | MySQL 字段 | 访问方式 |
|:---|:---|:---|:---|
| 🛍️ 商品图片 | `lacc-public` | `products.image_url` | 公开 URL，直接访问 |
| 👤 用户头像 | `lacc-private` | `user_profiles.avatar_object_key` | 预签名 URL（10 分钟有效） |

### 相关接口

| 接口 | 方法 | 说明 | 权限 |
|:---|:---|:---|:---|
| `/api/v1/files/public-image` | `POST` | 上传商品图片 | 管理员 Token |
| `/api/v1/files/avatar` | `POST` | 上传用户头像 | 用户 Token |
| `/api/v1/files/avatar/url` | `GET` | 获取头像预签名 URL | 用户 Token |

> 💡 MinIO 控制台：http://localhost:9001（默认账号 `minioadmin` / `minioadmin123`）

---

## 👥 组织与权限（RBAC）

系统内置完整的企业级权限管理体系：

```
                    ┌──────────┐
                    │  超级管理员  │
                    └─────┬────┘
          ┌───────────┬───┴───┬───────────┐
      ┌───▼───┐  ┌───▼───┐  ┌▼──────┐  ┌─▼─────┐
      │ 市场部 │  │ 采购部 │  │ 配送部 │  │ 仓储部 │
      └───┬───┘  └───┬───┘  └──┬────┘  └──┬────┘
          │          │         │          │
      角色权限    角色权限    角色权限    角色权限
```

| 模块 | 说明 |
|:---|:---|
| 🏢 **部门管理** | 市场部 / 采购部 / 财务部 / 配送管理部 / 仓储部 / 技术部 |
| 👨‍💼 **员工管理** | 后台登录、角色分配 |
| 👤 **消费者管理** | 用户端账号、禁用、重置密码 |
| 🔐 **角色权限** | 按岗位配置可见页面与操作权限 |

管理后台入口：`员工管理` / `消费者管理` / `角色权限` / `部门管理`

---

## 🗺️ 地图 API 配置（高德）

管理后台的地图功能（订单热力图等）使用 **高德 JS API**。

### 配置方法

在 `frontend/admin-web/` 下创建 `.env.local` 文件：

```ini
VITE_AMAP_KEY=你的高德Key
VITE_AMAP_SECURITY_JS_CODE=你的安全密钥
```

然后重启前端开发服务器即可。

> 💡 未配置时会使用仓库内的默认值（仅用于快速演示）。

---

## ❓ 常见问题

<details>
<summary><b>🔴 Docker 构建时 pip / Maven 拉依赖失败</b></summary>

本项目已配置国内镜像：
- Python → 清华 PyPI 镜像
- Maven → 腾讯 Maven Public 镜像

如果仍然失败，通常是 **网络/代理/证书拦截** 导致。可尝试：

```powershell
docker compose -f .\infrastructure\docker-compose.yml build --no-cache
```

</details>

<details>
<summary><b>🔴 拉取基础镜像失败（EOF / failed to resolve）</b></summary>

先手动拉取验证：

```powershell
docker pull maven:3.9-eclipse-temurin-21
docker pull eclipse-temurin:21-jre
```

如果失败，在 Docker Desktop → Settings → Docker Engine 中添加镜像加速：

```json
{
  "registry-mirrors": [
    "https://mirror.ccs.tencentyun.com",
    "https://docker.mirrors.ustc.edu.cn",
    "https://hub-mirror.c.163.com"
  ]
}
```

**临时方案**（先跑通主后端）：

```powershell
docker compose -f .\infrastructure\docker-compose.yml up -d --build mysql redis api-backend
```

</details>

<details>
<summary><b>🟡 端口冲突（3306 / 8080 等）</b></summary>

- MySQL 已映射到 **3307**，宿主机连库用 `127.0.0.1:3307`
- 其它端口冲突：修改 `infrastructure/docker-compose.yml` 中对应服务的 `ports` 即可

</details>

<details>
<summary><b>🟡 npm 报 "running scripts is disabled"</b></summary>

PowerShell 执行策略限制。两种解决方式：

```powershell
# 方式一：用 npm.cmd 替代 npm（推荐，无需更改系统设置）
npm.cmd install
npm.cmd run dev:mp-weixin

# 方式二：放开执行策略（需要管理员权限）
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

</details>

<details>
<summary><b>🟡 管理端页面白屏</b></summary>

按顺序排查：
1. `Ctrl + Shift + R` 强制刷新（清缓存）
2. 暂时禁用浏览器插件
3. 打开 DevTools → Console 查看报错信息

</details>

---

## 📖 相关文档

| 文档 | 说明 |
|:---|:---|
| `低空冷链物流平台_实现方案.md` | 总体实施方案 |
| `Java_Python混合开发分配方案.md` | 技术栈分工说明 |
| `实施方案_模块化开发.md` | 模块化开发计划 |
| `功能实现差距分析.md` | 功能对照与差距分析 |

---

## 📝 数据库信息

| 项目 | 值 |
|:---|:---|
| 数据库名 | `yszc` |
| 宿主机端口 | `3307` |
| root 密码 | `1234` |
| 初始化脚本 | `db/schema.mysql.sql` |

> [!WARNING]
> 当你拉取最新代码新增了表时，建议执行 `docker compose down -v` 重新初始化数据库。

---

<p align="center">
  <sub>Made with ❤️ for Low-Altitude Cold Chain Logistics</sub>
</p>
