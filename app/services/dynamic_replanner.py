"""
dynamic_replanner.py  —— 动态重调度模块
==========================================
职责:
  1. 接收飞行中变更事件 (time_change / address_change)
  2. 评估四种策略 (WAIT / REORDER / RETURN / REASSIGN) 的可行性和代价
  3. 选择代价最小且可行的方案
  4. 返回具体的新路线 / 新航点序列 / 新 ETA (不只是建议文字)

设计原则:
  - 尽量增量更新, 不做全局重算
  - 改地址 (≤1km) 时只替换受影响的两段航边
  - 改时间时对剩余未访问点做局部重排
  - 所有方案必须通过电量可行性校验
"""

from __future__ import annotations

import copy
import logging
import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from app.services.advanced_route_planner import (
    ENERGY_CONFIG,
    FeasibilityResult,
    NoFlyZone,
    Point,
    SegmentResult,
    calculate_energy_pct,
    calculate_hover_energy_pct,
    calculate_segment,
    check_route_feasibility,
    evaluate_multi_stop_route,
    generate_route_waypoints,
    haversine_m,
    points_distance,
)

logger = logging.getLogger(__name__)

# ============================================================
# 一、策略常量与数据结构
# ============================================================

STRATEGY_WAIT = "WAIT"           # 等待: 按原顺序飞到目标点后等待新时间窗
STRATEGY_REORDER = "REORDER"     # 调序: 重排剩余配送点顺序以适配变更
STRATEGY_RETURN = "RETURN"       # 返航: 返回基站换电后重新出发
STRATEGY_REASSIGN = "REASSIGN"   # 转派: 将任务交给其他无人机


@dataclass
class ReplanStrategy:
    """单个策略的评估结果"""
    strategy: str
    feasible: bool
    cost_score: float               # 综合代价 (越低越好)
    time_cost_min: float            # 时间代价 (分钟)
    energy_cost_pct: float          # 能耗代价 (%)
    remaining_battery_pct: float    # 执行后剩余电量
    reason: str                     # 决策说明
    new_order_sequence: List[int]   # 新的配送顺序 (order_id 列表)
    new_waypoints: List[Tuple[float, float]]  # 新航点序列
    new_eta_minutes: int            # 新的 ETA


@dataclass
class ReplanResult:
    """重调度总结果"""
    event_type: str
    order_id: int
    drone_id: int
    selected_strategy: ReplanStrategy
    all_strategies: List[ReplanStrategy]
    warnings: List[str]


@dataclass
class DroneState:
    """无人机当前状态"""
    drone_id: int
    current_pos: Point
    battery_pct: int
    max_capacity_kg: float
    speed_mps: float


@dataclass
class RemainingTask:
    """剩余待配送任务"""
    order_id: int
    dest: Point
    cargo_weight_kg: float
    cold_chain_type: str = "standard"
    priority: str = "normal"
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None
    delivered: bool = False


# ============================================================
# 二、动态重调度器
# ============================================================

class DynamicReplanner:
    """飞行中动态重调度引擎"""

    def __init__(self, config: dict | None = None):
        self.config = config or ENERGY_CONFIG

    # ---------- 主入口 ----------

    def handle_event(
        self,
        event_type: str,
        drone_state: DroneState,
        base: Point,
        remaining_tasks: List[RemainingTask],
        target_order_id: int,
        no_fly_zones: List[NoFlyZone] | None = None,
        # 改时间专用参数
        new_time_window_start: Optional[datetime] = None,
        new_time_window_end: Optional[datetime] = None,
        # 改地址专用参数
        new_dest_lat: Optional[float] = None,
        new_dest_lng: Optional[float] = None,
        # 可选: 其他可用无人机 (转派用)
        other_drones: Optional[List[DroneState]] = None,
        # 换电时间
        swap_time_min: float = 5.0,
    ) -> ReplanResult:
        """
        处理飞行中变更事件

        返回: ReplanResult (含选中策略和所有策略评估结果)
        """
        nfzs = no_fly_zones or []
        warnings = []

        # 找到目标订单
        target_task = None
        for task in remaining_tasks:
            if task.order_id == target_order_id:
                target_task = task
                break

        if target_task is None:
            # 目标订单不在剩余任务中 (可能已送达)
            return ReplanResult(
                event_type=event_type,
                order_id=target_order_id,
                drone_id=drone_state.drone_id,
                selected_strategy=ReplanStrategy(
                    strategy="NONE", feasible=False, cost_score=float("inf"),
                    time_cost_min=0, energy_cost_pct=0, remaining_battery_pct=drone_state.battery_pct,
                    reason="目标订单不在剩余任务中 (可能已完成配送)",
                    new_order_sequence=[], new_waypoints=[], new_eta_minutes=0,
                ),
                all_strategies=[],
                warnings=["目标订单未找到"],
            )

        # 更新目标任务的参数
        if event_type == "time_change":
            target_task.time_window_start = new_time_window_start
            target_task.time_window_end = new_time_window_end

        elif event_type == "address_change":
            if new_dest_lat is not None and new_dest_lng is not None:
                old_dest = target_task.dest
                new_dest = Point(new_dest_lat, new_dest_lng)
                dist_delta = points_distance(old_dest, new_dest)
                if dist_delta > 1500:
                    return ReplanResult(
                        event_type=event_type,
                        order_id=target_order_id,
                        drone_id=drone_state.drone_id,
                        selected_strategy=self._empty_strategy("REJECTED", drone_state, f"安全限制: 更改地址的直线距离为 {dist_delta:.0f}m, 超过最大允许范围 1.5km (1500m), 请求被强制驳回。"),
                        all_strategies=[],
                        warnings=[f"地址变更距离({dist_delta:.0f}m)超过 1.5km 限制, 强制拒绝。"],
                    )
                target_task.dest = new_dest

        # 评估所有策略
        strategies = []

        # 策略1: WAIT
        wait_result = self._evaluate_wait(
            drone_state, base, remaining_tasks, target_task, nfzs
        )
        strategies.append(wait_result)

        # 策略2: REORDER
        reorder_result = self._evaluate_reorder(
            drone_state, base, remaining_tasks, target_task, nfzs
        )
        strategies.append(reorder_result)

        # 策略3: RETURN
        return_result = self._evaluate_return(
            drone_state, base, remaining_tasks, target_task, nfzs, swap_time_min
        )
        strategies.append(return_result)

        # 策略4: REASSIGN (需要有其他可用无人机)
        reassign_result = self._evaluate_reassign(
            drone_state, base, remaining_tasks, target_task, nfzs, other_drones
        )
        strategies.append(reassign_result)

        # 选择最优策略: 优先可行, 然后代价最低
        feasible_strategies = [s for s in strategies if s.feasible]
        if feasible_strategies:
            selected = min(feasible_strategies, key=lambda s: s.cost_score)
        else:
            # 都不可行, 选代价最低的 (通常是 RETURN)
            selected = min(strategies, key=lambda s: s.cost_score)
            warnings.append("所有策略均不完全可行, 选择了代价最低的方案")

        return ReplanResult(
            event_type=event_type,
            order_id=target_order_id,
            drone_id=drone_state.drone_id,
            selected_strategy=selected,
            all_strategies=strategies,
            warnings=warnings,
        )

    # ---------- 策略1: WAIT (等待) ----------

    def _evaluate_wait(
        self,
        drone: DroneState,
        base: Point,
        remaining_tasks: List[RemainingTask],
        target_task: RemainingTask,
        no_fly_zones: List[NoFlyZone],
    ) -> ReplanStrategy:
        """
        等待策略: 按原顺序飞行, 到达目标点后等待新时间窗

        适用: 时间窗微调 (延后不多), 电量充足
        """
        cfg = self.config
        # 保持原顺序
        task_order = [t for t in remaining_tasks if not t.delivered]
        stops = [t.dest for t in task_order]
        weights = [t.cargo_weight_kg for t in task_order]

        if not stops:
            return self._empty_strategy(STRATEGY_WAIT, drone, "无剩余配送任务")

        # 评估路线
        eval_result = evaluate_multi_stop_route(
            base=drone.current_pos,  # 从当前位置出发 (不是基站)
            stops=stops,
            cargo_weights=weights,
            max_capacity_kg=drone.max_capacity_kg,
            battery_pct=drone.battery_pct,
            no_fly_zones=no_fly_zones,
            config=cfg,
            cold_chain_types=[t.cold_chain_type for t in task_order],
            priorities=[t.priority for t in task_order],
        )

        # 估算等待时间
        wait_time_min = 0.0
        if target_task.time_window_start:
            now = datetime.utcnow()
            # 找到 target_task 在序列中的位置, 计算到达时间
            target_idx = next(
                (i for i, t in enumerate(task_order) if t.order_id == target_task.order_id), -1
            )
            if target_idx >= 0:
                cumulative_time = 0.0
                for i in range(target_idx + 1):
                    if i < len(eval_result["segments"]):
                        cumulative_time += eval_result["segments"][i].flight_time_min
                        cumulative_time += cfg.get("delivery_duration_min", 2.0)
                arrival = now + timedelta(minutes=cumulative_time)
                if arrival < target_task.time_window_start:
                    wait_time_min = (target_task.time_window_start - arrival).total_seconds() / 60.0

        # 等待耗电
        wait_energy = calculate_hover_energy_pct(wait_time_min, cfg)
        total_energy = eval_result["total_energy_pct"] + wait_energy
        total_time = eval_result["total_time_min"] + wait_time_min

        # 加上返航到基站
        return_energy = calculate_energy_pct(
            points_distance(stops[-1], base), 0, drone.max_capacity_kg, config=cfg
        )
        remaining_battery = drone.battery_pct - total_energy - return_energy

        feasible = (
            eval_result["feasible"] and
            remaining_battery >= cfg["battery_reserve_pct"]
        )

        # 代价: 时间代价 + 能耗代价 (等待时间越长代价越高)
        cost = total_time * 0.6 + total_energy * 0.4 + wait_time_min * 0.5

        waypoints = generate_route_waypoints(
            [drone.current_pos] + stops + [base], step_distance_m=500.0
        )

        return ReplanStrategy(
            strategy=STRATEGY_WAIT,
            feasible=feasible,
            cost_score=round(cost, 2),
            time_cost_min=round(total_time, 2),
            energy_cost_pct=round(total_energy, 2),
            remaining_battery_pct=round(remaining_battery, 1),
            reason=f"按原顺序配送, {'等待' + str(round(wait_time_min, 1)) + '分钟' if wait_time_min > 0 else '无需等待'}。"
                   f"总耗时{total_time:.1f}min, 总能耗{total_energy:.1f}%, "
                   f"返航后剩余电量{remaining_battery:.1f}%",
            new_order_sequence=[t.order_id for t in task_order],
            new_waypoints=waypoints,
            new_eta_minutes=math.ceil(total_time),
        )

    # ---------- 策略2: REORDER (调整顺序) ----------

    def _evaluate_reorder(
        self,
        drone: DroneState,
        base: Point,
        remaining_tasks: List[RemainingTask],
        target_task: RemainingTask,
        no_fly_zones: List[NoFlyZone],
    ) -> ReplanStrategy:
        """
        调序策略: 对剩余未配送点做局部重排, 找到更优顺序

        方法: 有限枚举 (剩余点通常 ≤ 5-6 个) 或最近邻贪心
        """
        cfg = self.config
        undelivered = [t for t in remaining_tasks if not t.delivered]

        if len(undelivered) <= 1:
            return self._evaluate_wait(drone, base, remaining_tasks, target_task, no_fly_zones)

        # 如果点数 ≤ 6, 全排列; 否则用贪心 + 局部搜索
        if len(undelivered) <= 6:
            best_order = self._exhaustive_search(drone, base, undelivered, no_fly_zones)
        else:
            best_order = self._greedy_nearest_neighbor(drone, base, undelivered, no_fly_zones)
            best_order = self._two_opt_improve(drone, base, best_order, no_fly_zones)

        stops = [t.dest for t in best_order]
        weights = [t.cargo_weight_kg for t in best_order]

        eval_result = evaluate_multi_stop_route(
            base=drone.current_pos,
            stops=stops,
            cargo_weights=weights,
            max_capacity_kg=drone.max_capacity_kg,
            battery_pct=drone.battery_pct,
            no_fly_zones=no_fly_zones,
            config=cfg,
            cold_chain_types=[t.cold_chain_type for t in best_order],
            priorities=[t.priority for t in best_order],
        )

        return_energy = calculate_energy_pct(
            points_distance(stops[-1], base), 0, drone.max_capacity_kg, config=cfg
        )
        remaining_battery = drone.battery_pct - eval_result["total_energy_pct"] - return_energy
        feasible = eval_result["feasible"] and remaining_battery >= cfg["battery_reserve_pct"]

        total_time = eval_result["total_time_min"]
        total_energy = eval_result["total_energy_pct"]
        cost = total_time * 0.6 + total_energy * 0.4

        waypoints = generate_route_waypoints(
            [drone.current_pos] + stops + [base], step_distance_m=500.0
        )

        return ReplanStrategy(
            strategy=STRATEGY_REORDER,
            feasible=feasible,
            cost_score=round(cost, 2),
            time_cost_min=round(total_time, 2),
            energy_cost_pct=round(total_energy, 2),
            remaining_battery_pct=round(remaining_battery, 1),
            reason=f"调整配送顺序为 {[t.order_id for t in best_order]}。"
                   f"总耗时{total_time:.1f}min, 总能耗{total_energy:.1f}%, "
                   f"返航后剩余电量{remaining_battery:.1f}%",
            new_order_sequence=[t.order_id for t in best_order],
            new_waypoints=waypoints,
            new_eta_minutes=math.ceil(total_time),
        )

    # ---------- 策略3: RETURN (返航换电) ----------

    def _evaluate_return(
        self,
        drone: DroneState,
        base: Point,
        remaining_tasks: List[RemainingTask],
        target_task: RemainingTask,
        no_fly_zones: List[NoFlyZone],
        swap_time_min: float = 5.0,
    ) -> ReplanStrategy:
        """
        返航策略: 返回基站换电, 然后重新出发完成剩余任务

        代价: 返航时间 + 换电时间 + 重新出发配送时间
        """
        cfg = self.config
        undelivered = [t for t in remaining_tasks if not t.delivered]

        # 返航能耗
        return_dist = points_distance(drone.current_pos, base)
        return_energy = calculate_energy_pct(return_dist, 0, drone.max_capacity_kg, config=cfg)
        return_time = (return_dist / max(drone.speed_mps, 1.0)) / 60.0

        # 返航可行性
        can_return = (drone.battery_pct - return_energy) >= cfg["battery_reserve_pct"]

        if not can_return:
            return ReplanStrategy(
                strategy=STRATEGY_RETURN,
                feasible=False,
                cost_score=float("inf"),
                time_cost_min=0,
                energy_cost_pct=0,
                remaining_battery_pct=drone.battery_pct - return_energy,
                reason="电量不足以安全返航",
                new_order_sequence=[],
                new_waypoints=[],
                new_eta_minutes=0,
            )

        # 换电后满电重新出发
        new_battery = 100
        # 重新规划剩余任务 (从基站出发)
        best_order = self._greedy_nearest_neighbor_from(base, undelivered)
        stops = [t.dest for t in best_order]
        weights = [t.cargo_weight_kg for t in best_order]

        eval_result = evaluate_multi_stop_route(
            base=base,
            stops=stops,
            cargo_weights=weights,
            max_capacity_kg=drone.max_capacity_kg,
            battery_pct=new_battery,
            no_fly_zones=no_fly_zones,
            config=cfg,
            cold_chain_types=[t.cold_chain_type for t in best_order],
            priorities=[t.priority for t in best_order],
        )

        total_time = return_time + swap_time_min + eval_result["total_time_min"]
        total_energy = return_energy + eval_result["total_energy_pct"]
        remaining_battery = new_battery - eval_result["total_energy_pct"]

        feasible = eval_result["feasible"] and remaining_battery >= cfg["battery_reserve_pct"]
        cost = total_time * 0.6 + total_energy * 0.4 + swap_time_min * 0.3  # 换电有额外代价

        waypoints = generate_route_waypoints(
            [drone.current_pos, base] + stops + [base], step_distance_m=500.0
        )

        return ReplanStrategy(
            strategy=STRATEGY_RETURN,
            feasible=feasible,
            cost_score=round(cost, 2),
            time_cost_min=round(total_time, 2),
            energy_cost_pct=round(total_energy, 2),
            remaining_battery_pct=round(remaining_battery, 1),
            reason=f"返航换电 (返航{return_time:.1f}min + 换电{swap_time_min}min), "
                   f"满电后重新配送。总耗时{total_time:.1f}min",
            new_order_sequence=[t.order_id for t in best_order],
            new_waypoints=waypoints,
            new_eta_minutes=math.ceil(total_time),
        )

    # ---------- 策略4: REASSIGN (转派) ----------

    def _evaluate_reassign(
        self,
        drone: DroneState,
        base: Point,
        remaining_tasks: List[RemainingTask],
        target_task: RemainingTask,
        no_fly_zones: List[NoFlyZone],
        other_drones: Optional[List[DroneState]] = None,
    ) -> ReplanStrategy:
        """
        转派策略: 将目标订单从当前无人机移除, 交给其他无人机

        条件: 需要有其他可用无人机
        """
        cfg = self.config

        if not other_drones:
            return ReplanStrategy(
                strategy=STRATEGY_REASSIGN,
                feasible=False,
                cost_score=float("inf"),
                time_cost_min=0,
                energy_cost_pct=0,
                remaining_battery_pct=drone.battery_pct,
                reason="无其他可用无人机, 无法转派",
                new_order_sequence=[],
                new_waypoints=[],
                new_eta_minutes=0,
            )

        # 当前无人机: 移除目标订单, 继续送剩余的
        remaining_without_target = [
            t for t in remaining_tasks
            if not t.delivered and t.order_id != target_task.order_id
        ]

        # 评估当前无人机去掉目标后的路线
        if remaining_without_target:
            stops = [t.dest for t in remaining_without_target]
            weights = [t.cargo_weight_kg for t in remaining_without_target]
            eval_current = evaluate_multi_stop_route(
                base=drone.current_pos, stops=stops, cargo_weights=weights,
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=cfg,
                cold_chain_types=[t.cold_chain_type for t in remaining_without_target],
                priorities=[t.priority for t in remaining_without_target]
            )
            current_time = eval_current["total_time_min"]
            current_energy = eval_current["total_energy_pct"]
            current_feasible = eval_current["feasible"]
        else:
            current_time = 0
            current_energy = 0
            current_feasible = True

        # 找最优的接手无人机
        best_other = None
        best_other_time = float("inf")
        for other in other_drones:
            if other.drone_id == drone.drone_id:
                continue
            if target_task.cargo_weight_kg > other.max_capacity_kg:
                continue
            # 其他无人机从基站出发送目标订单
            eval_other = evaluate_multi_stop_route(
                base=base, stops=[target_task.dest],
                cargo_weights=[target_task.cargo_weight_kg],
                max_capacity_kg=other.max_capacity_kg,
                battery_pct=other.battery_pct,
                no_fly_zones=no_fly_zones, config=cfg,
                cold_chain_types=[target_task.cold_chain_type],
                priorities=[target_task.priority]
            )
            if eval_other["feasible"] and eval_other["total_time_min"] < best_other_time:
                best_other = other
                best_other_time = eval_other["total_time_min"]

        if best_other is None:
            return ReplanStrategy(
                strategy=STRATEGY_REASSIGN,
                feasible=False,
                cost_score=float("inf"),
                time_cost_min=0,
                energy_cost_pct=0,
                remaining_battery_pct=drone.battery_pct,
                reason="无其他无人机能完成该订单配送",
                new_order_sequence=[],
                new_waypoints=[],
                new_eta_minutes=0,
            )

        total_time = max(current_time, best_other_time)
        total_energy = current_energy  # 当前无人机的能耗
        remaining_battery = drone.battery_pct - current_energy

        feasible = current_feasible and remaining_battery >= cfg["battery_reserve_pct"]
        cost = total_time * 0.6 + total_energy * 0.4

        # 当前无人机的新航点
        if remaining_without_target:
            wp_points = [drone.current_pos] + [t.dest for t in remaining_without_target] + [base]
        else:
            wp_points = [drone.current_pos, base]
        waypoints = generate_route_waypoints(wp_points, step_distance_m=500.0)

        return ReplanStrategy(
            strategy=STRATEGY_REASSIGN,
            feasible=feasible,
            cost_score=round(cost, 2),
            time_cost_min=round(total_time, 2),
            energy_cost_pct=round(total_energy, 2),
            remaining_battery_pct=round(remaining_battery, 1),
            reason=f"订单 {target_task.order_id} 转派给无人机 {best_other.drone_id}。"
                   f"当前机继续配送剩余 {len(remaining_without_target)} 单, "
                   f"转派机预计 {best_other_time:.1f}min 完成",
            new_order_sequence=[t.order_id for t in remaining_without_target],
            new_waypoints=waypoints,
            new_eta_minutes=math.ceil(total_time),
        )

    # ---------- 辅助: 路径排序算法 ----------

    def _exhaustive_search(
        self,
        drone: DroneState,
        base: Point,
        tasks: List[RemainingTask],
        no_fly_zones: List[NoFlyZone],
    ) -> List[RemainingTask]:
        """全排列搜索最优顺序 (≤6 个点)"""
        from itertools import permutations
        cfg = self.config

        best_order = tasks[:]
        best_cost = float("inf")

        for perm in permutations(tasks):
            perm_list = list(perm)
            stops = [t.dest for t in perm_list]
            weights = [t.cargo_weight_kg for t in perm_list]

            eval_result = evaluate_multi_stop_route(
                base=drone.current_pos, stops=stops, cargo_weights=weights,
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=cfg,
                cold_chain_types=[t.cold_chain_type for t in perm_list],
                priorities=[t.priority for t in perm_list]
            )

            cost = eval_result["total_time_min"] * 0.6 + eval_result["total_energy_pct"] * 0.4
            if not eval_result["feasible"]:
                cost += 10000

            if cost < best_cost:
                best_cost = cost
                best_order = perm_list

        return best_order

    def _greedy_nearest_neighbor(
        self,
        drone: DroneState,
        base: Point,
        tasks: List[RemainingTask],
        no_fly_zones: List[NoFlyZone],
    ) -> List[RemainingTask]:
        """最近邻贪心排序 (从无人机当前位置出发)"""
        remaining = tasks[:]
        result = []
        current = drone.current_pos

        while remaining:
            nearest = min(remaining, key=lambda t: points_distance(current, t.dest))
            result.append(nearest)
            current = nearest.dest
            remaining.remove(nearest)

        return result

    def _greedy_nearest_neighbor_from(
        self,
        start: Point,
        tasks: List[RemainingTask],
    ) -> List[RemainingTask]:
        """最近邻贪心排序 (从指定点出发)"""
        remaining = tasks[:]
        result = []
        current = start

        while remaining:
            nearest = min(remaining, key=lambda t: points_distance(current, t.dest))
            result.append(nearest)
            current = nearest.dest
            remaining.remove(nearest)

        return result

    def _two_opt_improve(
        self,
        drone: DroneState,
        base: Point,
        tasks: List[RemainingTask],
        no_fly_zones: List[NoFlyZone],
    ) -> List[RemainingTask]:
        """2-opt 局部搜索改进"""
        cfg = self.config
        current = tasks[:]
        improved = True

        while improved:
            improved = False
            for i in range(len(current) - 1):
                for j in range(i + 1, len(current)):
                    # 翻转 i..j 段
                    new_order = current[:i] + list(reversed(current[i:j + 1])) + current[j + 1:]

                    old_cost = self._quick_route_cost(drone, base, current)
                    new_cost = self._quick_route_cost(drone, base, new_order)

                    if new_cost < old_cost:
                        current = new_order
                        improved = True

        return current

    def _quick_route_cost(
        self,
        drone: DroneState,
        base: Point,
        tasks: List[RemainingTask],
    ) -> float:
        """快速计算路线代价 (只用距离, 不做完整能耗评估)"""
        if not tasks:
            return 0.0
        total = points_distance(drone.current_pos, tasks[0].dest)
        for i in range(len(tasks) - 1):
            total += points_distance(tasks[i].dest, tasks[i + 1].dest)
        total += points_distance(tasks[-1].dest, base)
        return total

    def _empty_strategy(self, strategy: str, drone: DroneState, reason: str) -> ReplanStrategy:
        """空策略 (无任务时)"""
        return ReplanStrategy(
            strategy=strategy,
            feasible=True,
            cost_score=0,
            time_cost_min=0,
            energy_cost_pct=0,
            remaining_battery_pct=drone.battery_pct,
            reason=reason,
            new_order_sequence=[],
            new_waypoints=[],
            new_eta_minutes=0,
        )


# 全局单例
replanner = DynamicReplanner()