# services（v2 混合微服务）

本目录用于承载按 `Java_Python混合开发分配方案.md` 拆分的 **Java + Python 微服务**，与仓库根目录现有的 FastAPI 单体（`app/`）并存。

## 目录

- `auth-service/`：管理端登录与 JWT（Java / Spring Boot）
- `order-service/`：订单创建/查询/派单（Java / Spring Boot）
- `inventory-service/`：库存查询/调整（Java / Spring Boot）
- `payment-service/`：支付（模拟）与幂等（Java / Spring Boot）
- `route-service-python/`：路线规划（Python / FastAPI）
- `analytics-service-python/`：指标聚合（Python / FastAPI）
- `iot-service-python/`：无人机遥测接入（Python / FastAPI，预留 MQTT）
- `gateway/`：Kong 声明式路由
- `contracts/`：跨服务契约（Kafka 事件、公共 DTO 约定）

## 一键构建（Java）

在仓库根目录执行：

```bash
mvn -f services/pom.xml -DskipTests package
```
