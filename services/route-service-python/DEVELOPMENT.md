# 航线规划算法自研开发指南

本文档介绍如何在 `route-service-python` 服务中开发和集成您自研的航线规划算法。

## 1. 核心开发文件

您所有的算法逻辑应编写在以下文件中：
`e:\low-altitude-cold-chain\services\route-service-python\algorithm_core.py`

## 2. 数据交互流程

系统已为您处理好了数据库的读取与回写，您只需要关注 Python 对象层的逻辑：

### 输入数据 (Input)
当 API 被调用时，系统会自动从数据库读取订单和配送点信息，并封装为 `RouteRequest` 对象传给您的算法：

```python
@dataclass
class RouteRequest:
    order_id: int          # 订单 ID
    start: GeoPoint        # 起点 (lat, lng, alt) -> 对应配送点坐标
    end: GeoPoint          # 终点 (lat, lng, alt) -> 对应订单收货坐标
    drone_id: int          # 执行任务的无人机 ID
    drone_speed: float     # 无人机巡航速度 (m/s)
    # 更多属性...
```

### 输出数据 (Output)
您的算法计算完成后，需要返回一个 `RouteResult` 对象。系统会自动将其持久化到数据库的 `routes` 和 `route_points` 表中：

```python
@dataclass
class RouteResult:
    waypoints: List[GeoPoint]  # 路径点序列（包含经纬度，系统会自动存入 route_points 表）
    total_distance_m: float    # 路径总长度（米）
    eta_seconds: int           # 预计飞行耗时（秒）
    valid: bool                # 算法执行是否成功
    error_msg: Optional[str]   # 如果失败，填入错误原因
```

## 3. 开发步骤

1.  **实现 `plan` 方法**：
    打开 `algorithm_core.py`，在 `RoutePlanner.plan` 方法中编写您的航线规划逻辑（如 A*、Dijkstra、RRT* 等）。

2.  **定义路径点**：
    将计算出的经纬度坐标按顺序存入 `waypoints` 列表。

3.  **返回结果**：
    构造 `RouteResult` 并返回。

## 4. 如何测试

1.  确保后台服务正在运行。
2.  调用 API 接口：
    `GET /api/v1/routes/plan?order_ids=3`
3.  系统会：
    - 从 `orders` 获取订单 3 的坐标。
    - 运行您的 `RoutePlanner.plan`。
    - 将结果写入数据库。
    - 返回生成的 `route_id` 和路径预览。

---

**提示**：您无需关心 SQL 语句或数据库连接，只需要在 `algorithm_core.py` 中处理数学逻辑和坐标计算即可。
