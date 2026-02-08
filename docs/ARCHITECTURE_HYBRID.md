# 低空冷链物流平台（Java + Python 混合架构）落地说明

本仓库当前已包含一个可运行的 **FastAPI 单体后端**（`app/`）与管理端（`admin-web/`）。
根据 `Java_Python混合开发分配方案.md` 与 `实施方案_模块化开发.md`，新增一套 **可并行开发/可渐进迁移** 的混合微服务骨架（`services/`）。

> 目标：让 Java 团队与 Python 团队能在同一仓库内按模块独立交付；同时保留现有单体作为“legacy / 参考实现”，避免一次性大迁移造成停摆。

## 服务划分（v2）

| 模块 | 语言 | 目录 | 对外 API 前缀 |
|---|---|---|---|
| 认证与权限（管理端） | Java | `services/auth-service` | `/api/v1/auth/*` |
| 订单服务 | Java | `services/order-service` | `/api/v1/orders/*` |
| 库存服务 | Java | `services/inventory-service` | `/api/v1/inventory/*` |
| 支付服务（模拟） | Java | `services/payment-service` | `/api/v1/payments/*` |
| 路线优化 | Python | `services/route-service-python` | `/api/v1/routes/*` |
| 数据分析/指标 | Python | `services/analytics-service-python` | `/api/v1/analytics/*` |
| IoT/MQTT（无人机遥测接入，预留） | Python | `services/iot-service-python` | `/api/v1/iot/*` |
| API 网关（Kong，声明式配置） | Kong | `services/gateway` | `:8000` 汇聚入口 |

## 通信模式（v2 最小可用）

- 同步：`order-service` 在派单时调用 `route-service-python` 的路线规划接口（HTTP）。
- 异步：Kafka 事件契约保留在 `services/contracts/`（后续逐步把“状态变更→事件→下游更新”落地）。

## 迁移策略

1. **新功能优先落在 v2 服务**（`services/*`），通过网关对外提供统一入口。
2. 现有单体 `app/` 暂不删除；当某模块在 v2 完全覆盖后，再逐步下线单体同名接口。
3. 数据库短期可 **共享同一个 MySQL**（便于快速联通）；稳定后可按服务拆库/拆表。

