
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple

# ============================================================
# 一、全局能耗配置 (单机型场景, 未来可扩展为 drone_models 表)
# ============================================================

ENERGY_CONFIG = {
    "base_energy_pct_per_km": 3.0,       # 空载飞行能耗 (%/km)
    "weight_energy_factor": 1.5,          # 载重附加系数 (每满载增加 150% 基础能耗)
    "hover_power_pct_per_min": 0.8,       # 悬停耗电率 (%/min)
    "speed_energy_factor": 0.005,         # 速度平方项系数 (空气阻力)
    "battery_reserve_pct": 15,            # 安全返航预留电量底线 (%)
    "battery_reserve_margin": 5,          # 额外安全裕度 (%)
    "soc_reserve_pct": 20.0,              # 空中异常动态改单最低电量红线 (%)
    "delivery_duration_min": 2.0,         # 每单投递操作耗时 (min)
    "default_cruise_speed_mps": 12.0,     # 默认巡航速度 (m/s)
    "max_speed_mps": 18.0,               # 最大允许速度 (m/s)
    "min_speed_mps": 5.0,                # 最低允许速度 (m/s)
    "vtol_time_min": 0.5,                 # 垂直起降单次耗时 (min)
    "vtol_energy_pct": 1.0,               # 垂直起降单次耗电 (%)
    "weather_energy_penalty": 1.0,        # 天气能耗系数 (1.0为正常，遇大风下雪调高)
    "weather_speed_penalty": 1.0,         # 天气限速系数 (1.0为正常，恶劣天气调低)
}


# ============================================================
# 二、数据结构
# ============================================================

@dataclass
class Point:
    """经纬、高度坐标点 (包含3D)"""
    lat: float
    lng: float
    alt: float = 0.0

    def as_tuple(self) -> Tuple[float, float, float]:
        return (self.lat, self.lng, self.alt)


@dataclass
class NoFlyZone:
    """禁飞区 (多边形)"""
    zone_id: int
    polygon: List[Point]           # 多边形顶点 (按顺序)
    fence_type: str = "forbidden"  # forbidden / restricted
    is_active: bool = True
    valid_from: Optional[float] = None  # 生效起始时间戳 (秒)
    valid_until: Optional[float] = None # 生效结束时间戳 (秒)

    def is_currently_active(self, current_timestamp: float) -> bool:
        if not self.is_active:
            return False
        if self.valid_from is not None and current_timestamp < self.valid_from:
            return False
        if self.valid_until is not None and current_timestamp > self.valid_until:
            return False
        return True


@dataclass
class SegmentResult:
    """单段航线计算结果"""
    start: Point
    end: Point
    waypoints: List[Point]         # 实际飞行路径点 (含绕飞)
    distance_m: float              # 实际飞行距离 (含绕飞)
    energy_pct: float              # 该段能耗百分比
    flight_time_min: float         # 飞行时间 (分钟)
    speed_mps: float               # 推荐飞行速度
    detour: bool = False           # 是否发生了绕飞


@dataclass
class FeasibilityResult:
    """电量可行性校验结果"""
    feasible: bool
    total_energy_pct: float        # 总能耗 (含返航)
    remaining_battery_pct: float   # 完成后剩余电量
    return_energy_pct: float       # 返航所需电量
    safety_margin_pct: float       # 安全裕度
    bottleneck_index: int = -1     # 不可行时, 哪段开始超限 (-1=全程可行)
    message: str = ""


# ============================================================
# 三、Haversine 距离计算
# ============================================================

def haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """计算两个经纬度坐标之间的直线距离 (米)"""
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def points_distance(p1: Point, p2: Point) -> float:
    """两点之间的距离 (米)"""
    return haversine_m(p1.lat, p1.lng, p2.lat, p2.lng)


# ============================================================
# 四、能耗模型
# ============================================================

def calculate_energy_pct(
    distance_m: float,
    cargo_weight_kg: float,
    max_capacity_kg: float,
    speed_mps: float | None = None,
    config: dict | None = None,
) -> float:
    """
    计算一段飞行的电量消耗百分比

    公式:  E = (d / 1000) * (α + β * (w / W_max) + γ * v²)

    参数:
        distance_m:      飞行距离 (米)
        cargo_weight_kg: 当前载重 (kg)
        max_capacity_kg: 无人机最大载重 (kg)
        speed_mps:       飞行速度 (m/s), None 则取默认巡航速度
        config:          能耗配置, None 则取全局默认配置

    返回:
        电量消耗百分比 (%)
    """
    cfg = config or ENERGY_CONFIG
    alpha = cfg["base_energy_pct_per_km"]
    beta = cfg["weight_energy_factor"]
    gamma = cfg["speed_energy_factor"]
    v = speed_mps or cfg["default_cruise_speed_mps"]

    load_ratio = (cargo_weight_kg / max_capacity_kg) if max_capacity_kg > 0 else 0.0
    load_ratio = min(load_ratio, 1.0)  # 不超过满载

    weather_penalty = cfg.get("weather_energy_penalty", 1.0)
    energy_per_km = (alpha + beta * load_ratio + gamma * (v ** 2)) * weather_penalty
    distance_km = distance_m / 1000.0
    return distance_km * energy_per_km


def calculate_hover_energy_pct(duration_min: float, config: dict | None = None) -> float:
    """计算悬停等待的电量消耗百分比"""
    cfg = config or ENERGY_CONFIG
    return duration_min * cfg["hover_power_pct_per_min"]


def calculate_delivery_energy_pct(num_deliveries: int = 1, config: dict | None = None) -> float:
    """计算投递操作的电量消耗 (悬停投递)"""
    cfg = config or ENERGY_CONFIG
    duration = num_deliveries * cfg["delivery_duration_min"]
    return calculate_hover_energy_pct(duration, cfg)


def recommend_speed(
    cargo_weight_kg: float,
    max_capacity_kg: float,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    battery_pct: int = 100,
    config: dict | None = None,
) -> float:

    cfg = config or ENERGY_CONFIG
    base_speed = cfg["default_cruise_speed_mps"]
    min_speed = cfg["min_speed_mps"]
    max_speed = cfg["max_speed_mps"]

    load_ratio = (cargo_weight_kg / max_capacity_kg) if max_capacity_kg > 0 else 0.0

    # 载重惩罚: 载重越重速度越低以节省电量
    if load_ratio > 0.8:
        base_speed -= 2.0
    elif load_ratio > 0.5:
        base_speed -= 1.0

    # 冷链加速: 冷链货物需要尽快送达, 但电量不足时不加
    if cold_chain_type in ("frozen", "cold") and battery_pct > 40:
        base_speed += 2.0

    # 优先级调整
    if priority == "urgent":
        base_speed += 3.0
    elif priority == "energy":
        base_speed -= 2.0

    # 低电量保护: 电量低于30%时降速
    if battery_pct < 30:
        base_speed = min(base_speed, 8.0)

    # 天气限速惩罚
    speed_penalty = cfg.get("weather_speed_penalty", 1.0)
    base_speed *= speed_penalty

    return max(min_speed, min(max_speed * speed_penalty, base_speed))


def estimate_flight_time_min(distance_m: float, speed_mps: float) -> float:
    """估算飞行时间 (分钟)"""
    if speed_mps <= 0:
        return float("inf")
    return (distance_m / speed_mps) / 60.0


def calculate_altitude_layer(start: Point, end: Point) -> float:
    """
    计算航线海拔层级规划 (Altitude Layering)
    将空域按高度分层（如 100m, 120m, 140m）
    东向西行驶分配单数层，南向北分配双数层，实现立体交通分流
    """
    dy = end.lat - start.lat
    dx = end.lng - start.lng
    angle = math.degrees(math.atan2(dy, dx))
    
    # 角度范围 -180 到 180 (正东为0, 逆时针为正)
    if -45 < angle <= 45:
        # 向东飞
        return 100.0
    elif 45 < angle <= 135:
        # 向北飞
        return 120.0
    elif angle > 135 or angle <= -135:
        # 向西飞
        return 140.0
    else:
        # 向南飞
        return 160.0


# ============================================================
# 五、禁飞区检测与绕飞
# ============================================================

def _cross_product(o: Point, a: Point, b: Point) -> float:
    """向量叉积 OA × OB"""
    return (a.lat - o.lat) * (b.lng - o.lng) - (a.lng - o.lng) * (b.lat - o.lat)


def _segments_intersect(p1: Point, p2: Point, p3: Point, p4: Point) -> bool:
    """判断线段 p1-p2 和 p3-p4 是否相交"""
    d1 = _cross_product(p3, p4, p1)
    d2 = _cross_product(p3, p4, p2)
    d3 = _cross_product(p1, p2, p3)
    d4 = _cross_product(p1, p2, p4)

    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True

    # 共线情况 (简化处理, 检查端点是否在线段上)
    EPS = 1e-10
    if abs(d1) < EPS and _on_segment(p3, p1, p4):
        return True
    if abs(d2) < EPS and _on_segment(p3, p2, p4):
        return True
    if abs(d3) < EPS and _on_segment(p1, p3, p2):
        return True
    if abs(d4) < EPS and _on_segment(p1, p4, p2):
        return True

    return False


def _on_segment(p: Point, q: Point, r: Point) -> bool:
    """判断点 q 是否在线段 p-r 上 (已知共线)"""
    return (min(p.lat, r.lat) <= q.lat <= max(p.lat, r.lat) and
            min(p.lng, r.lng) <= q.lng <= max(p.lng, r.lng))


def _point_in_polygon(point: Point, polygon: List[Point]) -> bool:
    """射线法判断点是否在多边形内"""
    n = len(polygon)
    inside = False
    j = n - 1
    for i in range(n):
        pi, pj = polygon[i], polygon[j]
        if ((pi.lng > point.lng) != (pj.lng > point.lng)) and \
           (point.lat < (pj.lat - pi.lat) * (point.lng - pi.lng) / (pj.lng - pi.lng) + pi.lat):
            inside = not inside
        j = i
    return inside


def segment_intersects_polygon(start: Point, end: Point, polygon: List[Point]) -> bool:
    """检查线段是否与多边形相交 (包括穿越和端点在内部)"""
    n = len(polygon)
    # 1. 检查线段是否穿越多边形的任一边
    for i in range(n):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % n]
        if _segments_intersect(start, end, p1, p2):
            return True
    # 2. 检查线段端点是否在多边形内部
    if _point_in_polygon(start, polygon) or _point_in_polygon(end, polygon):
        return True
    return False


def check_no_fly_zones(
    start: Point,
    end: Point,
    no_fly_zones: List[NoFlyZone],
    current_timestamp: float | None = None,
) -> List[NoFlyZone]:
    """
    检查航段是否穿越禁飞区

    返回: 被穿越的禁飞区列表 (空列表 = 无冲突)
    """
    import time
    ts = current_timestamp if current_timestamp is not None else time.time()

    conflicts = []
    for nfz in no_fly_zones:
        if not nfz.is_currently_active(ts):
            continue
        if nfz.fence_type != "forbidden":
            continue
        if segment_intersects_polygon(start, end, nfz.polygon):
            conflicts.append(nfz)
    return conflicts


def _polygon_centroid(polygon: List[Point]) -> Point:
    """计算多边形质心"""
    n = len(polygon)
    if n == 0:
        return Point(0, 0)
    lat_sum = sum(p.lat for p in polygon)
    lng_sum = sum(p.lng for p in polygon)
    return Point(lat_sum / n, lng_sum / n)


def generate_detour_waypoints(
    start: Point,
    end: Point,
    nfz: NoFlyZone,
    buffer_m: float = 100.0,
) -> List[Point]:
    """
    生成绕飞航点: 沿禁飞区多边形外侧绕飞

    策略:
      1. 找到多边形上离 start→end 连线最远的两侧顶点
      2. 选择总绕飞距离较短的一侧
      3. 在选定侧的顶点外侧添加缓冲偏移作为航点

    参数:
        start:    起点
        end:      终点
        nfz:      需要绕飞的禁飞区
        buffer_m: 绕飞缓冲距离 (米), 航点在多边形外侧偏移此距离

    返回: 绕飞航点列表 (不含 start 和 end)
    """
    polygon = nfz.polygon
    if len(polygon) < 3:
        return []

    centroid = _polygon_centroid(polygon)

    # 为每个顶点计算带缓冲偏移的外侧点
    buffered_vertices = []
    for v in polygon:
        # 方向: 从质心指向顶点, 再延伸 buffer_m
        dist = points_distance(centroid, v)
        if dist < 1.0:
            buffered_vertices.append(v)
            continue
        ratio = (dist + buffer_m) / dist
        new_lat = centroid.lat + (v.lat - centroid.lat) * ratio
        new_lng = centroid.lng + (v.lng - centroid.lng) * ratio
        buffered_vertices.append(Point(new_lat, new_lng))

    # 找两条绕飞路径 (顺时针和逆时针), 选更短的
    # 找到离 start 最近的顶点作为入口, 离 end 最近的作为出口
    n = len(buffered_vertices)
    enter_idx = min(range(n), key=lambda i: points_distance(start, buffered_vertices[i]))
    exit_idx = min(range(n), key=lambda i: points_distance(end, buffered_vertices[i]))

    if enter_idx == exit_idx:
        return [buffered_vertices[enter_idx]]

    # 顺时针路径
    cw_path = []
    i = enter_idx
    while True:
        cw_path.append(buffered_vertices[i])
        if i == exit_idx:
            break
        i = (i + 1) % n

    # 逆时针路径
    ccw_path = []
    i = enter_idx
    while True:
        ccw_path.append(buffered_vertices[i])
        if i == exit_idx:
            break
        i = (i - 1) % n

    # 计算两条路径总长度, 选短的
    def path_length(path: List[Point]) -> float:
        total = points_distance(start, path[0])
        for j in range(len(path) - 1):
            total += points_distance(path[j], path[j + 1])
        total += points_distance(path[-1], end)
        return total

    cw_len = path_length(cw_path)
    ccw_len = path_length(ccw_path)

    return cw_path if cw_len <= ccw_len else ccw_path


def parse_no_fly_zones(geofence_rows: List[dict]) -> List[NoFlyZone]:
    """
    从数据库 geofences 表记录解析禁飞区

    参数:
        geofence_rows: 数据库查询结果列表, 每条记录包含:
            - id, name, fence_type, geometry_json, is_active

    返回: NoFlyZone 列表
    """
    zones = []
    for row in geofence_rows:
        if not row.get("is_active", True):
            continue
        if row.get("fence_type", "forbidden") != "forbidden":
            continue
        try:
            geom = row.get("geometry_json", "[]")
            if isinstance(geom, str):
                geom = json.loads(geom)
            # 支持两种格式:
            # 格式1: [[lat, lng], [lat, lng], ...]
            # 格式2: [{"lat": ..., "lng": ...}, ...]
            polygon = []
            for pt in geom:
                if isinstance(pt, dict):
                    polygon.append(Point(lat=float(pt["lat"]), lng=float(pt["lng"])))
                elif isinstance(pt, (list, tuple)) and len(pt) >= 2:
                    polygon.append(Point(lat=float(pt[0]), lng=float(pt[1])))
            if len(polygon) >= 3:
                # Handle time boundaries if present
                valid_from = None
                valid_until = None
                if "valid_from" in row and row["valid_from"]:
                    valid_from = row["valid_from"].timestamp() if hasattr(row["valid_from"], "timestamp") else float(row["valid_from"])
                if "valid_until" in row and row["valid_until"]:
                    valid_until = row["valid_until"].timestamp() if hasattr(row["valid_until"], "timestamp") else float(row["valid_until"])

                zones.append(NoFlyZone(
                    zone_id=row.get("id", 0),
                    polygon=polygon,
                    fence_type=row.get("fence_type", "forbidden"),
                    is_active=True,
                    valid_from=valid_from,
                    valid_until=valid_until,
                ))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            continue
    return zones


# ============================================================
# 六、单段航线计算 (整合能耗 + 禁飞区 + 速度推荐)
# ============================================================

def calculate_segment(
    start: Point,
    end: Point,
    cargo_weight_kg: float,
    max_capacity_kg: float,
    no_fly_zones: List[NoFlyZone] | None = None,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    battery_pct: int = 100,
    config: dict | None = None,
) -> SegmentResult:
    """
    计算两点之间的单段飞行(考虑禁飞区绕飞)
    """
    nfzs = no_fly_zones or []
    cfg = config or ENERGY_CONFIG

    # 1. 推荐速度
    speed = recommend_speed(
        cargo_weight_kg, max_capacity_kg,
        cold_chain_type, priority, battery_pct, cfg
    )

    # 海拔分层计算
    layer_alt = calculate_altitude_layer(start, end)
    start.alt = layer_alt
    end.alt = layer_alt

    detour = False
    waypoints = [start]

    # 2. 禁飞区检测
    conflicts = check_no_fly_zones(start, end, nfzs)
    
    if not conflicts:
        waypoints.append(end)
    else:
        # TODO: 处理重叠禁飞区 (目前只简单处理第一个冲突)
        # 实际项目中可能需要更复杂的 A* 或 RRT 绕飞算法
        first_conflict = conflicts[0]
        detour_wps = generate_detour_waypoints(start, end, first_conflict)
        if detour_wps:
            waypoints.extend(detour_wps)
            detour = True
        waypoints.append(end)

    # 3. 计算实际距离 (沿航点)
    # 给所有绕飞点加上高度
    for wp in waypoints:
        wp.alt = layer_alt
    
    # 重新检查绕飞路线是否有新冲突 (简化处理: 若仍有冲突仍返回距离)
    total_distance = 0.0
    for i in range(len(waypoints) - 1):
        total_distance += points_distance(waypoints[i], waypoints[i + 1])
        
    # 4. VTOL 垂直起降惩罚 (如果这是起飞或降落段, 由上层调用者额外加上)
    # 此处仅计算"水平飞行" + "绕飞"的距离

    # 5. 计算能耗和时间
    energy = calculate_energy_pct(total_distance, cargo_weight_kg, max_capacity_kg, speed, cfg)
    flight_time = estimate_flight_time_min(total_distance, speed)

    return SegmentResult(
        start=start,
        end=end,
        waypoints=waypoints,
        distance_m=total_distance,
        energy_pct=energy,
        flight_time_min=flight_time,
        speed_mps=speed,
        detour=detour,
    )


# ============================================================
# 七、多段航线电量可行性校验
# ============================================================

def check_route_feasibility(
    segments: List[SegmentResult],
    return_segment: SegmentResult,
    current_battery_pct: int,
    num_deliveries: int = 0,
    config: dict | None = None,
) -> FeasibilityResult:
    """
    校验整条路线的电量可行性

    参数:
        segments:           各配送段的计算结果列表
        return_segment:     最后一个配送点返回基站的航段
        current_battery_pct: 当前电量百分比
        num_deliveries:     配送点数量 (用于计算投递悬停耗电)
        config:             能耗配置

    校验逻辑:
        在路径上每一个点, 都必须满足:
        已消耗电量 + 从当前点返回基站的电量 + 安全预留 ≤ 当前电量

    返回: FeasibilityResult
    """
    cfg = config or ENERGY_CONFIG
    reserve = cfg["battery_reserve_pct"]
    margin = cfg["battery_reserve_margin"]
    total_reserve = reserve + margin

    # 计算投递操作的总耗电
    delivery_energy = calculate_delivery_energy_pct(num_deliveries, cfg)

    base = return_segment.end
    cumulative_energy = 0.0
    return_energy = return_segment.energy_pct

    for idx, seg in enumerate(segments):
        cumulative_energy += seg.energy_pct
        # 每次投递后加上投递耗电
        cumulative_energy += calculate_delivery_energy_pct(1, cfg)

        # 逐点真实校验：从当前配送点直飞回基站的能耗 ( e(node->base) )
        # 这里使用空载计算直接飞返基站的能量来做最底线安全预估
        dist_to_base = points_distance(seg.end, base)
        ret_speed = recommend_speed(0.0, 0.0, None, None, current_battery_pct, cfg)
        remaining_for_return = calculate_energy_pct(dist_to_base, 0.0, 0.0, ret_speed, cfg)

        total_needed = cumulative_energy + remaining_for_return + total_reserve
        if total_needed > current_battery_pct:
            return FeasibilityResult(
                feasible=False,
                total_energy_pct=cumulative_energy + return_energy + delivery_energy,
                remaining_battery_pct=current_battery_pct - cumulative_energy - return_energy,
                return_energy_pct=return_energy,
                safety_margin_pct=current_battery_pct - total_needed,
                bottleneck_index=idx,
                message=f"电量不足: 第{idx+1}段后累计消耗{cumulative_energy:.1f}% + "
                        f"返航{remaining_for_return:.1f}% + 预留{total_reserve}% = "
                        f"{total_needed:.1f}%, 超过当前电量{current_battery_pct}%",
            )

    # 全程可行
    total_energy = cumulative_energy + return_energy
    remaining = current_battery_pct - total_energy
    return FeasibilityResult(
        feasible=True,
        total_energy_pct=total_energy,
        remaining_battery_pct=remaining,
        return_energy_pct=return_energy,
        safety_margin_pct=remaining - total_reserve,
        message=f"电量充足: 总消耗{total_energy:.1f}%, 返航后剩余{remaining:.1f}%, "
                f"安全裕度{remaining - total_reserve:.1f}%",
    )


def check_single_trip_feasibility(
    base: Point,
    destination: Point,
    cargo_weight_kg: float,
    max_capacity_kg: float,
    battery_pct: int,
    no_fly_zones: List[NoFlyZone] | None = None,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    config: dict | None = None,
) -> FeasibilityResult:
    """
    快速校验单程往返可行性 (基站 → 配送点 → 基站)
    """
    cfg = config or ENERGY_CONFIG

    # 去程 (带货)
    outbound = calculate_segment(
        base, destination, cargo_weight_kg, max_capacity_kg,
        no_fly_zones, cold_chain_type, priority, battery_pct, cfg,
    )

    # 回程 (空载)
    inbound = calculate_segment(
        destination, base, 0.0, max_capacity_kg,
        no_fly_zones, None, None, battery_pct, cfg,
    )

    return check_route_feasibility(
        segments=[outbound],
        return_segment=inbound,
        current_battery_pct=battery_pct,
        num_deliveries=1,
        config=cfg,
    )


# ============================================================
# 八、多点串联路线的能耗评估
# ============================================================

def evaluate_multi_stop_route(
    base: Point,
    stops: List[Point],
    cargo_weights: List[float],
    max_capacity_kg: float,
    battery_pct: int,
    no_fly_zones: List[NoFlyZone] | None = None,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    config: dict | None = None,
    cold_chain_types: List[str] | None = None,
    priorities: List[str] | None = None,
) -> dict:
    """
    评估多点串联路线 (基站 → 点1 → 点2 → ... → 基站)

    参数:
        base:            基站坐标
        stops:           配送点坐标列表 (已排序)
        cargo_weights:   每个配送点卸货重量列表
        max_capacity_kg: 无人机最大载重
        battery_pct:     当前电量
        no_fly_zones:    禁飞区列表
        cold_chain_type: 冷链类型
        priority:        优先级
        config:          能耗配置

    返回: {
        "feasible": bool,
        "feasibility": FeasibilityResult,
        "segments": [SegmentResult, ...],
        "return_segment": SegmentResult,
        "total_distance_m": float,
        "total_time_min": float,
        "total_energy_pct": float,
        "all_waypoints": [(lat, lng), ...],
    }
    """
    cfg = config or ENERGY_CONFIG
    nfzs = no_fly_zones or []

    segments = []
    total_cargo = sum(cargo_weights)
    current_cargo = total_cargo
    all_waypoints = []

    # 基站 → 第1个配送点
    prev = base
    for i, stop in enumerate(stops):
        # 优先从 list 参数中获取
        curr_cold_chain = (cold_chain_types[i] if cold_chain_types and i < len(cold_chain_types) else cold_chain_type)
        curr_priority = (priorities[i] if priorities and i < len(priorities) else priority)

        seg = calculate_segment(
            prev, stop, current_cargo, max_capacity_kg,
            nfzs, curr_cold_chain, curr_priority, battery_pct, cfg,
        )
        segments.append(seg)

        # 收集航点
        for wp in seg.waypoints:
            all_waypoints.append(wp.as_tuple())

        # 卸货: 减少载重
        if i < len(cargo_weights):
            current_cargo -= cargo_weights[i]
            current_cargo = max(0.0, current_cargo)
        prev = stop

    # 最后一个配送点 → 基站 (空载返航)
    return_seg = calculate_segment(
        prev, base, 0.0, max_capacity_kg,
        nfzs, None, None, battery_pct, cfg,
    )
    # 返航航点
    for wp in return_seg.waypoints:
        all_waypoints.append(wp.as_tuple())

    # 可行性校验
    feasibility = check_route_feasibility(
        segments, return_seg, battery_pct, len(stops), cfg,
    )

    total_distance = sum(s.distance_m for s in segments) + return_seg.distance_m
    total_time = sum(s.flight_time_min for s in segments) + return_seg.flight_time_min
    total_time += len(stops) * cfg["delivery_duration_min"]  # 投递时间
    
    # 冷链TSP配送次序惩罚: 如果先送了常温再送冷链，给与巨额时间惩罚，迫使调度器拒绝此顺序
    cold_penalty_min = 0.0
    if cold_chain_types:
        seen_standard = False
        for ct in cold_chain_types:
            if ct in ("standard", "") or not ct:
                seen_standard = True
            elif ct in ("cold", "frozen") and seen_standard:
                # 发现了冷链配送排在了常温配送之后，加入 500 分钟惩罚
                cold_penalty_min += 500.0
    
    total_energy = sum(s.energy_pct for s in segments) + return_seg.energy_pct
    total_energy += calculate_delivery_energy_pct(len(stops), cfg)

    # 记录该路线是否触发了冷链次序违规惩罚
    is_cold_chain_violated = cold_penalty_min > 0
    total_time += cold_penalty_min

    return {
        "feasible": feasibility.feasible,
        "feasibility": feasibility,
        "segments": segments,
        "return_segment": return_seg,
        "total_distance_m": total_distance,
        "total_time_min": total_time,
        "total_energy_pct": total_energy,
        "all_waypoints": all_waypoints,
        "cold_chain_violated": is_cold_chain_violated,
    }


# ============================================================
# 九、路径插值 (生成前端渲染用的航点序列)
# ============================================================

def interpolate_segment(start: Point, end: Point, step_distance_m: float = 500.0) -> List[Point]:
    """
    在两点之间按固定步长插值生成航点

    返回: 包含 start 和 end 的航点列表
    """
    dist = points_distance(start, end)
    if dist <= step_distance_m:
        return [start, end]

    num_steps = max(2, int(dist / step_distance_m))
    points = []
    for i in range(num_steps + 1):
        ratio = i / num_steps
        lat = start.lat + (end.lat - start.lat) * ratio
        lng = start.lng + (end.lng - start.lng) * ratio
        points.append(Point(lat, lng))
    return points


def generate_route_waypoints(
    all_waypoints: List[Point],
    step_distance_m: float = 500.0,
) -> List[Tuple[float, float]]:
    """
    将粗粒度航点列表细化为前端可渲染的密集航点序列

    返回: [(lat, lng), ...] 元组列表
    """
    if len(all_waypoints) <= 1:
        return [(wp.lat, wp.lng) for wp in all_waypoints]

    result: List[Point] = []
    for i in range(len(all_waypoints) - 1):
        segment_pts = interpolate_segment(all_waypoints[i], all_waypoints[i + 1], step_distance_m)
        # 避免重复添加连接点
        if result and segment_pts:
            segment_pts = segment_pts[1:]
        result.extend(segment_pts)

    return [(p.lat, p.lng) for p in result]