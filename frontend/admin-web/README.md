# 管理端（Vue3 + Vite）

## 依赖
- Node.js 18+（建议 LTS）

## 启动后端（Docker）
先在仓库根目录启动后端（包含 `api-backend`，监听 `http://localhost:8000`）：

```powershell
cd E:\low-altitude-cold-chain
docker compose -f .\infrastructure\docker-compose.yml up -d --build
```

## 启动管理端（开发模式）
```powershell
cd E:\low-altitude-cold-chain\frontend\admin-web

# PowerShell 如果执行策略禁用脚本，请用 npm.cmd
npm.cmd install
npm.cmd run dev
```

打开：`http://localhost:5173`

说明：
- 默认通过 `vite.config.ts` 代理把 `/api/*`、`/ws/*` 转发到 `http://localhost:8000`，无需额外配置。
