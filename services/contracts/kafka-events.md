# Kafka 事件契约（v1）

为支持 Java/Python 服务之间的异步解耦，事件统一使用 JSON（UTF-8），并遵循统一 envelope：

```json
{
  "event_id": "uuid",
  "event_type": "order-created | order-status-changed | ...",
  "timestamp": "2026-02-08T10:00:00Z",
  "version": "1.0",
  "payload": {}
}
```

## Topics（建议）

- `order-events`
  - `order-created`
  - `order-dispatched`
  - `order-status-changed`
- `drone-telemetry`
- `coldchain-alerts`

> 本仓库当前仅提供最小可用的 HTTP 联通骨架；Kafka 生产/消费将按模块逐步补齐。

