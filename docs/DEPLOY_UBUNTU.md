# 部署到 Ubuntu 服务器（推荐：Docker Compose + Nginx + systemd）

本文以把本项目部署到一台 Ubuntu 服务器为目标，给出可直接照做的步骤。默认你希望部署：

- 后端：`api-backend`（FastAPI，端口 8000）
- 依赖：MySQL、Redis、MinIO（对象存储）
- 前端管理端：`frontend/admin-web`（静态文件，用 Nginx 托管）

项目内 `infrastructure/docker-compose.yml` 还包含 Kafka/MQTT 以及若干 Java/Python 微服务；如果你不需要它们，可以只启动必需服务（见下文）。

---

## 0. 你需要准备什么

- Ubuntu 22.04/24.04（一台能访问公网的服务器）
- 域名（推荐）
  - `admin.example.com`：管理端
  - `api.example.com`：后端 API + WebSocket
  - `s3.example.com`：MinIO 9000（对象访问域名，用于图片 URL）
  - （可选）`minio-console.example.com`：MinIO 9001 控制台
- 防火墙放行：`22`、`80`、`443`

---

## 1. 在 Ubuntu 上安装 Docker 与 Compose

以下命令在服务器上执行（以 root 或 sudo 用户执行）：

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg

sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo $VERSION_CODENAME) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

sudo systemctl enable --now docker
docker --version
docker compose version
```

（可选）把当前用户加入 docker 组，避免每次 sudo：

```bash
sudo usermod -aG docker "$USER"
newgrp docker
docker ps
```

---

## 2. 放置代码到服务器

推荐放到 `/opt` 或 `/srv`：

```bash
sudo mkdir -p /opt/low-altitude-cold-chain
sudo chown -R "$USER":"$USER" /opt/low-altitude-cold-chain
cd /opt/low-altitude-cold-chain

# 二选一：
# 1) 直接 git clone
git clone <你的仓库地址> .

# 2) 或者从本地打包上传（略）
```

---

## 3. 创建生产环境 `.env`（关键）

在仓库根目录创建 `.env`（和 `.env.example` 同级）。Compose 会读取它做变量替换；后端也会读取环境变量。

建议最少配置这些（示例值请替换）：

```bash
cat > .env <<'EOF'
# 数据库
MYSQL_DB=yszc
MYSQL_USER=root
MYSQL_PASSWORD=CHANGE_ME_STRONG_DB_PASSWORD

# 后端安全
SECRET_KEY=CHANGE_ME_RANDOM_LONG_SECRET
JWT_ALGORITHM=HS256

# MinIO（对象存储）
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=CHANGE_ME_STRONG_MINIO_PASSWORD
MINIO_PUBLIC_BUCKET=lacc-public
MINIO_PRIVATE_BUCKET=lacc-private

# 后端连接 MinIO（容器内）
MINIO_ENDPOINT=http://minio:9000
MINIO_SECURE=false

# 返回给前端的“公共访问基址”（非常重要）
# 这里建议用独立域名（配合 Nginx 反代到 9000）
MINIO_PUBLIC_BASE_URL=https://s3.example.com

# （可选）CORS 白名单。默认是 ["*"]，生产建议限制到你的域名。
# Pydantic 会解析 JSON 数组字符串
# ALLOWED_ORIGINS=["https://admin.example.com","https://api.example.com"]
EOF
```

注意：
- `MYSQL_PASSWORD` 和 `MINIO_ROOT_PASSWORD` 必须改成强密码。
- `MINIO_PUBLIC_BASE_URL` 要能被浏览器访问到，否则商品图片/头像 URL 会返回 “localhost:9000” 这类不可用地址。
- 除非你同时改造 `mysql` 容器的初始化逻辑，否则不要把 `MYSQL_USER` 改成非 `root`（当前 Compose 只设置了 root 密码，并不会自动创建业务用户）。

---

## 4. 生产用 Compose 覆盖文件（强烈推荐）

项目自带的 `infrastructure/docker-compose.yml` 会把 MySQL/Redis/MinIO 等端口直接暴露到公网（`0.0.0.0:*`）。生产环境建议只让 Nginx 暴露 80/443，其它端口只监听 `127.0.0.1` 或不暴露。

在 `infrastructure/` 新建一个只用于生产的覆盖文件，例如 `infrastructure/docker-compose.prod.yml`：

```bash
cat > infrastructure/docker-compose.prod.yml <<'EOF'
services:
  api-backend:
    ports:
      - "127.0.0.1:8000:8000"
    restart: unless-stopped

  mysql:
    # 如不需要从外部连接数据库，建议直接删掉 ports（最安全）
    ports:
      - "127.0.0.1:3307:3306"
    restart: unless-stopped

  redis:
    ports:
      - "127.0.0.1:6379:6379"
    restart: unless-stopped

  minio:
    ports:
      - "127.0.0.1:9000:9000"
      - "127.0.0.1:9001:9001"
    restart: unless-stopped

  zookeeper:
    ports:
      - "127.0.0.1:2181:2181"
    restart: unless-stopped

  kafka:
    ports:
      - "127.0.0.1:9092:9092"
      - "127.0.0.1:29092:29092"
    restart: unless-stopped

  mqtt:
    ports:
      - "127.0.0.1:1883:1883"
    restart: unless-stopped
EOF
```

如果你根本不需要 Kafka/MQTT/微服务，也可以不写它们的覆盖（后面只启动必要服务即可）。

---

## 5. 启动后端与依赖（最小集合）

从仓库根目录执行：

```bash
cd /opt/low-altitude-cold-chain

# 首次上线，如需清空旧数据（谨慎，会删 MySQL/MinIO 的卷）
# docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml down -v

# 只启动必须的服务（推荐）
docker compose \
  -f infrastructure/docker-compose.yml \
  -f infrastructure/docker-compose.prod.yml \
  up -d --build \
  mysql redis minio minio-init api-backend
```

检查运行状态与日志：

```bash
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml ps
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f api-backend
```

本机健康检查：

```bash
curl -fsS http://127.0.0.1:8000/api/v1/health
```

预期返回类似：

```json
{"ok":true,"time":"...Z"}
```

---

## 6. 安装并配置 Nginx（API + WebSocket + 前端静态）

安装 Nginx：

```bash
sudo apt-get install -y nginx
sudo systemctl enable --now nginx
```

### 6.1 API 反代（含 WebSocket）

创建 Nginx 站点：`/etc/nginx/sites-available/lacc-api.conf`

```nginx
server {
  listen 80;
  server_name api.example.com;

  client_max_body_size 50m;

  location /api/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }

  location /static/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
  }

  location /ws/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_read_timeout 3600;
  }
}
```

启用站点并检查配置：

```bash
sudo ln -sf /etc/nginx/sites-available/lacc-api.conf /etc/nginx/sites-enabled/lacc-api.conf
sudo nginx -t
sudo systemctl reload nginx
```

### 6.2 管理端前端（admin-web）

你有两种方式：

1) 在服务器上构建（需要 Node.js 20+）
2) 在本地/CI 构建后把 `dist/` 上传到服务器

这里给出“服务器构建”的方式（Node 安装方式很多，任选其一即可）：

```bash
cd /opt/low-altitude-cold-chain/frontend/admin-web
npm ci
npm run build
```

把 `dist/` 放到 Nginx 静态目录（也可以直接指向仓库内 dist）：

```bash
sudo mkdir -p /var/www/lacc-admin
sudo rsync -a --delete /opt/low-altitude-cold-chain/frontend/admin-web/dist/ /var/www/lacc-admin/
sudo chown -R www-data:www-data /var/www/lacc-admin
```

创建站点：`/etc/nginx/sites-available/lacc-admin.conf`

```nginx
server {
  listen 80;
  server_name admin.example.com;

  root /var/www/lacc-admin;
  index index.html;

  location / {
    try_files $uri $uri/ /index.html;
  }

  # 让前端同域访问 API（可选；也可以前端直接请求 api.example.com）
  location /api/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
  location /ws/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
  }
}
```

启用：

```bash
sudo ln -sf /etc/nginx/sites-available/lacc-admin.conf /etc/nginx/sites-enabled/lacc-admin.conf
sudo nginx -t
sudo systemctl reload nginx
```

### 6.3 MinIO（对象访问域名）

建议把 `s3.example.com` 反代到 `127.0.0.1:9000`，并确保 `.env` 里的 `MINIO_PUBLIC_BASE_URL=https://s3.example.com`。

`/etc/nginx/sites-available/lacc-minio.conf`：

```nginx
server {
  listen 80;
  server_name s3.example.com;

  client_max_body_size 200m;

  location / {
    proxy_pass http://127.0.0.1:9000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
  }
}
```

（可选）控制台单独域名反代到 `127.0.0.1:9001`，并只对白名单 IP 开放。

---

## 7. 配置 HTTPS（Let’s Encrypt）

用 certbot（以 Nginx 插件为例）：

```bash
sudo apt-get install -y certbot python3-certbot-nginx

# 按域名分别签发（示例）
sudo certbot --nginx -d api.example.com
sudo certbot --nginx -d admin.example.com
sudo certbot --nginx -d s3.example.com
```

续期测试：

```bash
sudo certbot renew --dry-run
```

---

## 8. 用 systemd 托管 Compose（开机自启）

创建 `/etc/systemd/system/lacc.service`：

```ini
[Unit]
Description=Low-Altitude Cold-Chain (docker compose)
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/low-altitude-cold-chain
ExecStart=/usr/bin/docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml up -d --build mysql redis minio minio-init api-backend
ExecStop=/usr/bin/docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

启用并启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now lacc.service
sudo systemctl status lacc.service --no-pager
```

---

## 9. 更新发布（滚动更新思路）

```bash
cd /opt/low-altitude-cold-chain
git pull

docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml build api-backend
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml up -d api-backend

docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f --tail=200 api-backend
```

数据库结构变更：
- `infrastructure/docker-compose.yml` 里 MySQL 会在“首次创建卷”时自动执行 `db/schema.mysql.sql`。
- 如果后续有增量 SQL，一般在 `db/migrations/`，需要你手动执行（或将来引入迁移工具）。

---

## 10. 备份与排障

### 10.1 MySQL 备份

```bash
# 备份（示例：把备份写到当前目录；-T 关闭 TTY，便于重定向）
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml exec -T mysql \
  sh -lc 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --databases "$MYSQL_DATABASE"' > mysql_backup.sql
```

### 10.2 查看日志

```bash
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f api-backend
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f mysql
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f minio
```

---

## 11. 常见坑

- `MINIO_PUBLIC_BASE_URL` 没改：前端拿到的图片 URL 仍是 `http://localhost:9000/...`，线上打不开。
- 端口全暴露：务必用 `docker-compose.prod.yml` 把 MySQL/Redis/MinIO 绑定到 `127.0.0.1` 或直接移除 `ports`。
- WebSocket 不通：Nginx 需要 `Upgrade`/`Connection` 头，并设置较长 `proxy_read_timeout`。
- 后端镜像构建依赖的 pip 镜像不可用：可在 `infrastructure/docker-compose.prod.yml` 覆盖 `api-backend.build.args`（例如改成 `https://pypi.org/simple`）后重新 `docker compose build api-backend`。
