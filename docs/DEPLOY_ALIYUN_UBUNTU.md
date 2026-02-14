# 阿里云 ECS Ubuntu 部署（逐步照做，含每一步命令）

适用范围：阿里云 ECS + Ubuntu 22.04/24.04，把本项目以“生产可用的最小集合”上线。

最小集合包含：
- 后端：`api-backend`（FastAPI，容器内 8000）
- 依赖：MySQL、Redis、MinIO（对象存储）
- 管理端：`frontend/admin-web`（Vite 构建后的静态站点）
- 入口：Nginx（统一对外 80/443，含 WebSocket、MinIO 反代）

说明：
- 项目 `infrastructure/docker-compose.yml` 还包含 Kafka/MQTT 和一些微服务。建议先按本文把最小集合跑通，再决定是否把其它服务也上线。
- 本文默认你会用域名与 HTTPS。没有域名也能跑（用 IP 访问），但证书、MinIO 公网 URL 等会不方便。

---

## 第 1 步：在阿里云创建 ECS（控制台）

1. 镜像：`Ubuntu 22.04 LTS` 或 `Ubuntu 24.04 LTS`
2. 规格：建议 `4C8G` 起（2C4G 也能跑但构建/数据库更紧）
3. 系统盘：建议 `60G+`
4. 公网：建议绑定 EIP（可选但推荐，后续换机不改解析）
5. 登录：建议 SSH 密钥对（其次再用密码）

---

## 第 2 步：配置安全组（控制台，最关键）

入方向放行：
- TCP `22`：来源只允许你的固定公网 IP（不要 `0.0.0.0/0`）
- TCP `80`：`0.0.0.0/0`
- TCP `443`：`0.0.0.0/0`

不要对公网放行（保持关闭）：
- `8000`（后端）
- `3306/3307`（MySQL）
- `6379`（Redis）
- `9000/9001`（MinIO）
- 其它中间件端口

原则：对外只开 80/443；其它服务只在服务器本机 `127.0.0.1` 监听，通过 Nginx 反代访问。

---

## 第 3 步：域名解析（可选但推荐）

先准备 3 个域名并解析到 ECS 公网 IP/EIP：
- `api.example.com`（后端 API + WebSocket）
- `admin.example.com`（管理端前端）
- `s3.example.com`（MinIO 9000 对象访问域名，用于图片/头像 URL）

在申请 Let’s Encrypt 证书前，DNS 必须已经生效。

---

## 第 4 步：SSH 登录服务器

在本地终端执行（示例）：

```bash
ssh ubuntu@<你的ECS公网IP>
```

如果你用密钥：

```bash
ssh -i ~/.ssh/your_key ubuntu@<你的ECS公网IP>
```

---

## 第 5 步：更新系统与安装基础工具（服务器）

```bash
sudo apt-get update
sudo apt-get -y upgrade
sudo apt-get install -y git curl ca-certificates ufw
```

---

## 第 6 步：（可选）开启 UFW 防火墙（服务器）

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

注意：安全组和 UFW 都会生效；任意一层拦住都会访问不到。

---

## 第 7 步：安装 Docker + Docker Compose（服务器）

```bash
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

---

## 第 8 步：配置免 sudo 使用 docker（服务器，推荐）

```bash
sudo usermod -aG docker "$USER"
newgrp docker
docker ps
```

---

## 第 9 步：拉取代码到服务器（服务器）

```bash
sudo mkdir -p /opt/low-altitude-cold-chain
sudo chown -R "$USER":"$USER" /opt/low-altitude-cold-chain
cd /opt/low-altitude-cold-chain

git clone <你的仓库地址> .
```

---

## 第 10 步：创建生产 `.env`（服务器，必须）

在仓库根目录创建 `.env`（和 `.env.example` 同级）：

```bash
cd /opt/low-altitude-cold-chain

cat > .env <<'EOF'
# MySQL（当前 compose 初始化只设置 root 密码；不要把 MYSQL_USER 改成非 root，除非你改了初始化逻辑）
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

# 后端连接 MinIO（容器内地址）
MINIO_ENDPOINT=http://minio:9000
MINIO_SECURE=false

# 返回给前端的“公网可访问对象基址”（非常重要）
# 下面会用 Nginx 把 s3.example.com 反代到 127.0.0.1:9000
MINIO_PUBLIC_BASE_URL=https://s3.example.com
EOF
```

强制要求：
- `MYSQL_PASSWORD` / `MINIO_ROOT_PASSWORD` 必须换成强密码
- `MINIO_PUBLIC_BASE_URL` 必须能被浏览器访问，否则图片/头像 URL 会变成 `localhost:9000` 之类的不可用地址

---

## 第 11 步：创建生产 Compose 覆盖文件（服务器，必须）

目的：避免把 MySQL/Redis/MinIO 端口暴露到公网；只监听 `127.0.0.1`。

```bash
cd /opt/low-altitude-cold-chain

cat > infrastructure/docker-compose.prod.yml <<'EOF'
services:
  api-backend:
    ports:
      - "127.0.0.1:8000:8000"
    restart: unless-stopped

  mysql:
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
EOF
```

---

## 第 12 步：启动最小集合容器（服务器）

```bash
cd /opt/low-altitude-cold-chain

docker compose \
  -f infrastructure/docker-compose.yml \
  -f infrastructure/docker-compose.prod.yml \
  up -d --build \
  mysql redis minio minio-init api-backend
```

查看状态：

```bash
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml ps
```

查看后端日志：

```bash
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f --tail=200 api-backend
```

---

## 第 13 步：本机自检后端（服务器）

```bash
curl -fsS http://127.0.0.1:8000/api/v1/health
```

如果这里都不通，先不要继续配 Nginx/证书，优先看容器日志排错。

---

## 第 14 步：安装 Nginx（服务器）

```bash
sudo apt-get install -y nginx
sudo systemctl enable --now nginx
```

---

## 第 15 步：配置 Nginx 反代 API + WebSocket（服务器）

```bash
sudo tee /etc/nginx/sites-available/lacc-api.conf >/dev/null <<'EOF'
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
EOF

sudo ln -sf /etc/nginx/sites-available/lacc-api.conf /etc/nginx/sites-enabled/lacc-api.conf
sudo nginx -t
sudo systemctl reload nginx
```

---

## 第 16 步：配置 Nginx 反代 MinIO 公网对象域名（服务器）

注意：`.env` 的 `MINIO_PUBLIC_BASE_URL` 需要与这里的域名一致（`s3.example.com`）。

```bash
sudo tee /etc/nginx/sites-available/lacc-s3.conf >/dev/null <<'EOF'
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
EOF

sudo ln -sf /etc/nginx/sites-available/lacc-s3.conf /etc/nginx/sites-enabled/lacc-s3.conf
sudo nginx -t
sudo systemctl reload nginx
```

（可选）MinIO 控制台 `9001` 不建议公网开放；如必须开放，建议另建域名并做 IP 白名单限制。

---

## 第 17 步：部署管理端前端 admin-web（服务器）

管理端的 API 请求默认是相对路径（`/api/v1/...`）。为了避免跨域和 CORS，推荐在 `admin.example.com` 这个站点也反代 `/api/` 与 `/ws/` 到后端。

### 17.1 构建前端（两种方式二选一）

方式 A：本地/CI 构建（推荐）
- 在你的开发机运行 `npm ci && npm run build`
- 把 `frontend/admin-web/dist/` 上传到服务器 `/var/www/lacc-admin/`

方式 B：服务器上构建（需要 Node.js 20+）

安装 Node.js 20（NodeSource）：

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
node -v
npm -v
```

构建并发布静态文件：

```bash
cd /opt/low-altitude-cold-chain/frontend/admin-web
npm ci
npm run build

sudo mkdir -p /var/www/lacc-admin
sudo rsync -a --delete dist/ /var/www/lacc-admin/
sudo chown -R www-data:www-data /var/www/lacc-admin
```

### 17.2 配置 Nginx 托管管理端 + 同域反代后端

```bash
sudo tee /etc/nginx/sites-available/lacc-admin.conf >/dev/null <<'EOF'
server {
  listen 80;
  server_name admin.example.com;

  root /var/www/lacc-admin;
  index index.html;

  location / {
    try_files $uri $uri/ /index.html;
  }

  # 同域反代 API，避免 CORS
  location /api/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
  }

  # 同域反代 WebSocket
  location /ws/ {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_read_timeout 3600;
  }
}
EOF

sudo ln -sf /etc/nginx/sites-available/lacc-admin.conf /etc/nginx/sites-enabled/lacc-admin.conf
sudo nginx -t
sudo systemctl reload nginx
```

---

## 第 18 步：配置 HTTPS（Let’s Encrypt，服务器）

确认三件事：
- 域名已解析到这台 ECS
- 安全组已放行 80/443
- Nginx 已能用 HTTP 正常访问

安装并签发证书：

```bash
sudo apt-get install -y certbot python3-certbot-nginx

sudo certbot --nginx -d api.example.com
sudo certbot --nginx -d admin.example.com
sudo certbot --nginx -d s3.example.com
```

验证自动续期：

```bash
sudo certbot renew --dry-run
```

---

## 第 19 步：设置开机自启（systemd 托管 compose，服务器）

```bash
sudo tee /etc/systemd/system/lacc.service >/dev/null <<'EOF'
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
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now lacc.service
sudo systemctl status lacc.service --no-pager
```

---

## 第 20 步：最终验收（外网）

```bash
curl -fsS https://api.example.com/api/v1/health
```

打开浏览器：
- `https://admin.example.com`（管理端）
- `https://s3.example.com`（MinIO 对象域名，通常会返回 XML/错误提示也正常，关键是能访问）

---

## 更新发布（上线后常用）

```bash
cd /opt/low-altitude-cold-chain
git pull

docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml build api-backend
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml up -d api-backend

docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml logs -f --tail=200 api-backend
```

---

## 备份（建议至少做 MySQL）

```bash
cd /opt/low-altitude-cold-chain
docker compose -f infrastructure/docker-compose.yml -f infrastructure/docker-compose.prod.yml exec -T mysql \
  sh -lc 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --databases "$MYSQL_DATABASE"' > mysql_backup.sql
```

---

## 常见问题排查

1) 图片/头像 URL 指向 `localhost:9000`
- 检查 `.env` 的 `MINIO_PUBLIC_BASE_URL` 是否是 `https://s3.example.com`
- 检查 Nginx 的 `s3.example.com` 是否正确反代到 `127.0.0.1:9000`

2) WebSocket 不通
- 确保 Nginx 的 `/ws/` 配了 `Upgrade`/`Connection`，并设置较长 `proxy_read_timeout`

3) 后端镜像构建 pip 源失败
- `infrastructure/docker-compose.yml` 里 `api-backend` build args 默认用了清华源；若你服务器网络环境不通，可在 `infrastructure/docker-compose.prod.yml` 里覆盖成 `https://pypi.org/simple` 后再 `docker compose build api-backend`

