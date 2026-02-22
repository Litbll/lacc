from __future__ import annotations

import copy
import logging
import math
import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from app.services.advanced_route_planner import (
    ENERGY_CONFIG,
    FeasibilityResult,
    NoFlyZone,
    Point,
    SegmentResult,
    calculate_delivery_energy_pct,
    calculate_energy_pct,
    calculate_segment,
    check_route_feasibility,
    evaluate_multi_stop_route,
    haversine_m,
    points_distance,
    recommend_speed,
    generate_route_waypoints,
)

logger = logging.getLogger(__name__)

@dataclass
class OrderTask:
    """配送任务 (从数据库 orders 表解析而来)"""
    order_id: int
    dest: Point                     # 配送目的地
    cargo_weight_kg: float          # 货物重量
    cold_chain_type: str = "standard"
    priority: str = "normal"
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None


@dataclass
class TrajectoryPoint:
    lat: float
    lng: float
    alt: float
    ts: datetime


@dataclass
class DroneUnit:
    drone_id: int
    battery_pct: int
    max_capacity_kg: float
    speed_mps: float
    current_pos: Point              # 当前位置 (通常在基站)
    available_time: datetime = field(default_factory=datetime.utcnow) # 预计可用时间 (支持预见性排班)


@dataclass
class BaseStation:
    point_id: int
    pos: Point
    name: str = ""


@dataclass
class RoutePlan:
    drone_id: int
    order_ids: List[int]
    order_sequence: List[int]       # 配送顺序 (order_id 列表)
    base: Point                     # 出发/返回基站
    waypoints: List[Tuple[float, float]]  # 前端渲染航点
    segments: List[dict]            # 每段详情
    total_distance_m: float
    total_energy_pct: float
    eta_minutes: int
    battery_after_return_pct: float
    feasible: bool
    takeoff_time: datetime = field(default_factory=datetime.utcnow)
    trajectory: List[TrajectoryPoint] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

@dataclass
class BatchPlanResult:
    plan_id: str
    routes: List[RoutePlan]
    unassigned_orders: List[int]
    warnings: List[str]
    statistics: dict

class SpatioTemporalCollisionChecker:
    
    def __init__(self, safe_distance_m: float = 20.0, time_margin_sec: float = 10.0):
        self.safe_distance_m = safe_distance_m
        self.time_margin_sec = time_margin_sec
        self.active_trajectories: Dict[int, List[TrajectoryPoint]] = {}
        
    def add_trajectory(self, drone_id: int, trajectory: List[TrajectoryPoint]):
        self.active_trajectories[drone_id] = trajectory
    def check_collision(self, candidate_trajectory: List[TrajectoryPoint]) -> Tuple[bool, int]:
        for pt_c in candidate_trajectory:
            c_ts = pt_c.ts
            for d_id, traj_a in self.active_trajectories.items():
                for pt_a in traj_a:
                    time_diff = abs((c_ts - pt_a.ts).total_seconds())
                    if time_diff <= self.time_margin_sec:
                        alt_diff = abs(pt_c.alt - pt_a.alt)
                        if alt_diff < self.safe_distance_m:
                            horiz_dist = haversine_m(pt_c.lat, pt_c.lng, pt_a.lat, pt_a.lng)
                            if horiz_dist < self.safe_distance_m:
                                return True, d_id
                                
        return False, -1

    def build_trajectory(self, base: Point, segments: list, takeoff_time: datetime, waypoints: List[Tuple[float, float, float]]) -> List[TrajectoryPoint]:
        traj: List[TrajectoryPoint] = []
        if not waypoints:
            return traj
            
        distances = [0.0]
        total_dist = 0.0
        for i in range(1, len(waypoints)):
            d = haversine_m(waypoints[i-1][0], waypoints[i-1][1], waypoints[i][0], waypoints[i][1])
            alt_diff = waypoints[i][2] - waypoints[i-1][2]
            d_3d = math.sqrt(d**2 + alt_diff**2)
            distances.append(d_3d)
            total_dist += d_3d
            
        total_time_min = sum(seg["flight_time_min"] for seg in segments)
        total_seconds = total_time_min * 60.0
        
        current_ts = takeoff_time
        traj.append(TrajectoryPoint(lat=waypoints[0][0], lng=waypoints[0][1], alt=waypoints[0][2], ts=current_ts))
        
        for i in range(1, len(waypoints)):
            if total_dist > 0:
                fraction = distances[i] / total_dist
                dt_seconds = total_seconds * fraction
            else:
                dt_seconds = 0
            current_ts += timedelta(seconds=dt_seconds)
            traj.append(TrajectoryPoint(lat=waypoints[i][0], lng=waypoints[i][1], alt=waypoints[i][2], ts=current_ts))
            
        return traj

class GMM_EM_Clusterer:
    def __init__(self, max_iters: int = 50, tol: float = 1e-4):
        self.max_iters = max_iters
        self.tol = tol

    def solve(
        self,
        tasks: List[OrderTask],
        drones: List[DroneUnit],
    ) -> List[Tuple[DroneUnit, List[OrderTask]]]:
        n_clusters = len(drones)
        n_tasks = len(tasks)
        
        if n_tasks == 0:
            return [(d, []) for d in drones]
        if n_clusters <= 1:
            return [(drones[0], tasks)]
            
        coords = [(t.dest.lat, t.dest.lng) for t in tasks]
        
        # 1. 随机初始化簇中心 (从订单位置中随机取)
        centers = random.sample(coords, min(n_clusters, n_tasks))
        while len(centers) < n_clusters:
            centers.append(centers[0])
            
        weights = [1.0 / n_clusters] * n_clusters
        # 二维多元高斯分布的 2x2 协方差矩阵
        covariances = [[[1e-4, 0.0], [0.0, 1e-4]] for _ in range(n_clusters)]
        assignments = []
        
        # EM 迭代
        for _ in range(self.max_iters):
            # 计算每个订单属于每个簇的概率
            probs = []
            for i in range(n_tasks):
                row_probs = []
                for k in range(n_clusters):
                    x = coords[i]
                    mu = centers[k]
                    cov = covariances[k]
                    
                    # 二维多元高斯密度计算
                    det = cov[0][0]*cov[1][1] - cov[0][1]*cov[1][0]
                    if det < 1e-12: # 防止奇异矩阵
                        cov[0][0] += 1e-6
                        cov[1][1] += 1e-6
                        det = cov[0][0]*cov[1][1] - cov[0][1]*cov[1][0]
                        
                    inv_cov_00 = cov[1][1] / det
                    inv_cov_01 = -cov[0][1] / det
                    inv_cov_10 = -cov[1][0] / det
                    inv_cov_11 = cov[0][0] / det
                    
                    dx = x[0] - mu[0]
                    dy = x[1] - mu[1]
                    
                    term = dx * (inv_cov_00*dx + inv_cov_01*dy) + dy * (inv_cov_10*dx + inv_cov_11*dy)
                    term = max(min(term, 100.0), -100.0)
                    norm_const = 1.0 / (2 * math.pi * math.sqrt(max(det, 1e-12)))
                    p = weights[k] * norm_const * math.exp(-0.5 * term)
                    row_probs.append(p)
                    
                row_sum = sum(row_probs)
                if row_sum == 0:
                    row_probs = [1.0 / n_clusters] * n_clusters
                else:
                    row_probs = [p / row_sum for p in row_probs]
                probs.append(row_probs)

            new_centers = []
            new_covariances = []
            new_weights = []
            
            for k in range(n_clusters):
                N_k = sum(p[k] for p in probs)
                if N_k <= 1e-9:
                    new_centers.append(centers[k])
                    new_covariances.append(covariances[k])
                    new_weights.append(0.0)
                    continue
                    
                c_lat = sum(probs[i][k] * coords[i][0] for i in range(n_tasks)) / N_k
                c_lng = sum(probs[i][k] * coords[i][1] for i in range(n_tasks)) / N_k
                new_centers.append((c_lat, c_lng))
                
                cov_00 = sum(probs[i][k] * (coords[i][0] - c_lat)**2 for i in range(n_tasks)) / N_k
                cov_11 = sum(probs[i][k] * (coords[i][1] - c_lng)**2 for i in range(n_tasks)) / N_k
                cov_01 = sum(probs[i][k] * (coords[i][0] - c_lat) * (coords[i][1] - c_lng) for i in range(n_tasks)) / N_k

                new_covariances.append([[cov_00 + 1e-6, cov_01], [cov_01, cov_11 + 1e-6]])
                new_weights.append(N_k / n_tasks)
                
            shift = sum(haversine_m(c[0], c[1], nc[0], nc[1]) for c, nc in zip(centers, new_centers))
            centers = new_centers
            covariances = new_covariances
            weights = new_weights
            assignments = probs
            if shift < self.tol:
                break

        clusters: List[List[OrderTask]] = [[] for _ in range(n_clusters)]
        drone_loads = [0.0] * n_clusters
        
        for i in range(n_tasks):
            task = tasks[i]
            task_probs = [(k, assignments[i][k]) for k in range(n_clusters)]
            task_probs.sort(key=lambda x: x[1], reverse=True)
            
            assigned = False
            for k, prob in task_probs:
                if drone_loads[k] + task.cargo_weight_kg <= drones[k].max_capacity_kg:
                    clusters[k].append(task)
                    drone_loads[k] += task.cargo_weight_kg
                    assigned = True
                    break
                    
            if not assigned:
                best_k = task_probs[0][0]
                clusters[best_k].append(task)
                drone_loads[best_k] += task.cargo_weight_kg

        result: List[Tuple[DroneUnit, List[OrderTask]]] = []
        for k in range(n_clusters):
            if not clusters[k]:
                result.append((drones[k], []))
                continue
                
            curr_p = drones[k].current_pos
            sorted_tasks = []
            unsorted = clusters[k][:]
            
            while unsorted:
                best_idx = 0
                best_dist = float('inf')
                for idx, t in enumerate(unsorted):
                    d = points_distance(curr_p, t.dest)
                    if d < best_dist:
                        best_dist = d
                        best_idx = idx
                next_task = unsorted.pop(best_idx)
                sorted_tasks.append(next_task)
                curr_p = next_task.dest
                
            result.append((drones[k], sorted_tasks))
            
        return result

class ALNS:
    def __init__(self, iterations: int = 200, temperature: float = 100.0, cooling_rate: float = 0.995):
        self.iterations = iterations
        self.temperature = temperature
        self.cooling_rate = cooling_rate

        self.destroy_ops = [
            ("random_remove", self._destroy_random),
            ("worst_remove", self._destroy_worst),
            ("related_remove", self._destroy_related),
        ]
        self.destroy_weights = [1.0] * len(self.destroy_ops)
        self.repair_ops = [
            ("greedy_insert", self._repair_greedy),
            ("regret_insert", self._repair_regret),
        ]
        self.repair_weights = [1.0] * len(self.repair_ops)

    def optimize(
        self,
        initial_solution: List[Tuple[DroneUnit, List[OrderTask]]],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict | None = None,
    ) -> List[Tuple[DroneUnit, List[OrderTask]]]:

        cfg = config or ENERGY_CONFIG
        current = copy.deepcopy(initial_solution)
        best = copy.deepcopy(current)
        current_cost = self._total_cost(current, base, no_fly_zones, cfg)
        best_cost = current_cost
        temp = self.temperature

        for iteration in range(self.iterations):

            destroy_idx = self._weighted_select(self.destroy_weights)
            destroy_name, destroy_fn = self.destroy_ops[destroy_idx]

            repair_idx = self._weighted_select(self.repair_weights)
            repair_name, repair_fn = self.repair_ops[repair_idx]

            candidate = copy.deepcopy(current)
            removed = destroy_fn(candidate, base, no_fly_zones, cfg)

            repair_fn(candidate, removed, base, no_fly_zones, cfg)

            candidate_cost = self._total_cost(candidate, base, no_fly_zones, cfg)

            delta = candidate_cost - current_cost
            if delta < 0 or random.random() < math.exp(-delta / max(temp, 0.01)):
                current = candidate
                current_cost = candidate_cost

                self.destroy_weights[destroy_idx] += 0.1
                self.repair_weights[repair_idx] += 0.1

                if current_cost < best_cost:
                    best = copy.deepcopy(current)
                    best_cost = current_cost

            temp *= self.cooling_rate

        return best
    def _total_cost(
        self,
        solution: List[Tuple[DroneUnit, List[OrderTask]]],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
        popup_cost: float = 0.0,
    ) -> float:
        total_energy = 0.0
        penalty = 0.0

        for drone, tasks in solution:
            if not tasks:
                continue

            total_weight = sum(t.cargo_weight_kg for t in tasks)
            if total_weight > drone.max_capacity_kg:
                penalty += 1000.0 * (total_weight / drone.max_capacity_kg)

            stops = [t.dest for t in tasks]
            weights = [t.cargo_weight_kg for t in tasks]

            eval_result = evaluate_multi_stop_route(
                base=base.pos, stops=[t.dest for t in tasks],
                cargo_weights=[t.cargo_weight_kg for t in tasks],
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=config,
                cold_chain_types=[t.cold_chain_type for t in tasks],
                priorities=[t.priority for t in tasks],
            )

            total_energy += eval_result["total_energy_pct"]

            if not eval_result["feasible"]:
                penalty += 2000.0

            cumulative_time = 0.0
            base_time = drone.available_time
            for i, task in enumerate(tasks):
                if i < len(eval_result["segments"]):
                    cumulative_time += eval_result["segments"][i].flight_time_min
                    cumulative_time += config.get("delivery_duration_min", 2.0)
                
                arrival_time = base_time + timedelta(minutes=cumulative_time)
                if task.time_window_end and arrival_time > task.time_window_end:
                    delta_t = (arrival_time - task.time_window_end).total_seconds() / 60.0
                    
                    if 0 < delta_t <= 5:
                        penalty += 50.0 * delta_t
                    elif delta_t > 5:
                        penalty += 250.0 + 500.0 * (delta_t - 5)

        return (total_energy * 10.0) + popup_cost + penalty

    def _destroy_random(
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], base: BaseStation, no_fly_zones: List[NoFlyZone], config: dict, removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        """随机移除"""
        all_tasks = []
        for _, tasks in solution:
            all_tasks.extend(tasks)

        n_remove = max(1, int(len(all_tasks) * removal_ratio))
        to_remove = random.sample(all_tasks, min(n_remove, len(all_tasks)))
        remove_ids = {t.order_id for t in to_remove}

        for i, (drone, tasks) in enumerate(solution):
            solution[i] = (drone, [t for t in tasks if t.order_id not in remove_ids])

        return to_remove

    def _destroy_worst(
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], base: BaseStation, no_fly_zones: List[NoFlyZone], config: dict, removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        task_costs = []
        for drone, tasks in solution:
            if len(tasks) <= 1:
                continue
            base_cost = self._total_cost([(drone, tasks)], base, no_fly_zones, config)
            for i, task in enumerate(tasks):
                remaining = tasks[:i] + tasks[i + 1:]
                new_cost = self._total_cost([(drone, remaining)], base, no_fly_zones, config) if remaining else 0
                saving = base_cost - new_cost  # 越大说明该任务导致的成本越高
                task_costs.append((task, -saving))

        task_costs.sort(key=lambda x: x[1])

        all_tasks = []
        for _, tasks in solution:
            all_tasks.extend(tasks)

        n_remove = max(1, int(len(all_tasks) * removal_ratio))
        to_remove = [tc[0] for tc in task_costs[:n_remove]]
        remove_ids = {t.order_id for t in to_remove}

        for i, (drone, tasks) in enumerate(solution):
            solution[i] = (drone, [t for t in tasks if t.order_id not in remove_ids])

        return to_remove

    def _destroy_related(
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], base: BaseStation, no_fly_zones: List[NoFlyZone], config: dict, removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        all_tasks = []
        for _, tasks in solution:
            all_tasks.extend(tasks)

        if not all_tasks:
            return []

        seed = random.choice(all_tasks)
        others = [(t, points_distance(seed.dest, t.dest)) for t in all_tasks if t.order_id != seed.order_id]
        others.sort(key=lambda x: x[1])

        n_remove = max(1, int(len(all_tasks) * removal_ratio))
        to_remove = [seed] + [o[0] for o in others[:n_remove - 1]]
        remove_ids = {t.order_id for t in to_remove}

        for i, (drone, tasks) in enumerate(solution):
            solution[i] = (drone, [t for t in tasks if t.order_id not in remove_ids])

        return to_remove

    def _repair_greedy(
        self,
        solution: List[Tuple[DroneUnit, List[OrderTask]]],
        removed: List[OrderTask],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
    ) -> None:
        for task in removed:
            best_cost = float("inf")
            best_drone_idx = 0
            best_pos = 0

            for d_idx, (drone, tasks) in enumerate(solution):
                current_weight = sum(t.cargo_weight_kg for t in tasks)
                if current_weight + task.cargo_weight_kg > drone.max_capacity_kg:
                    continue

                for pos in range(len(tasks) + 1):
                    new_tasks = tasks[:pos] + [task] + tasks[pos:]
                    cost = self._total_cost([(drone, new_tasks)], base, no_fly_zones, config)
                    if cost < best_cost:
                        best_cost = cost
                        best_drone_idx = d_idx
                        best_pos = pos

            drone, tasks = solution[best_drone_idx]
            tasks.insert(best_pos, task)
            solution[best_drone_idx] = (drone, tasks)

    def _repair_regret(
        self,
        solution: List[Tuple[DroneUnit, List[OrderTask]]],
        removed: List[OrderTask],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
    ) -> None:
        remaining = list(removed)

        while remaining:
            best_regret = -float("inf")
            best_task = None
            best_drone_idx = 0
            best_pos = 0

            for task in remaining:
                insertion_costs = []

                for d_idx, (drone, tasks) in enumerate(solution):
                    current_weight = sum(t.cargo_weight_kg for t in tasks)
                    if current_weight + task.cargo_weight_kg > drone.max_capacity_kg:
                        continue

                    for pos in range(len(tasks) + 1):
                        new_tasks = tasks[:pos] + [task] + tasks[pos:]
                        cost = self._total_cost([(drone, new_tasks)], base, no_fly_zones, config)
                        insertion_costs.append((cost, d_idx, pos))

                if not insertion_costs:
                    for d_idx, (drone, tasks) in enumerate(solution):
                        current_weight = sum(t.cargo_weight_kg for t in tasks)
                        if current_weight + task.cargo_weight_kg <= drone.max_capacity_kg:
                            insertion_costs.append((float("inf"), d_idx, len(tasks)))
                            break

                if not insertion_costs:
                    continue

                insertion_costs.sort(key=lambda x: x[0])
                best_insert = insertion_costs[0]
                second_best = insertion_costs[1] if len(insertion_costs) > 1 else insertion_costs[0]
                regret = second_best[0] - best_insert[0]

                if regret > best_regret or (regret == best_regret and best_task is None):
                    best_regret = regret
                    best_task = task
                    best_drone_idx = best_insert[1]
                    best_pos = best_insert[2]

            if best_task is None:
                break

            drone, tasks = solution[best_drone_idx]
            tasks.insert(best_pos, best_task)
            solution[best_drone_idx] = (drone, tasks)
            remaining.remove(best_task)
            removed.remove(best_task)

    def _weighted_select(self, weights: List[float]) -> int:
        total = sum(weights)
        r = random.random() * total
        cumulative = 0.0
        for i, w in enumerate(weights):
            cumulative += w
            if cumulative >= r:
                return i
        return len(weights) - 1

class RouteOptimizer:
    def __init__(
        self,
        optimization_mode: str = "balanced",
        gmm_max_iters: int = 50,
        alns_iterations: int = 200,
    ):
        self.optimization_mode = optimization_mode
        self.clusterer = GMM_EM_Clusterer(max_iters=gmm_max_iters)
        self.alns = ALNS(iterations=alns_iterations)
        self.collision_checker = SpatioTemporalCollisionChecker()

    def optimize_batch(
        self,
        tasks: List[OrderTask],
        drones: List[DroneUnit],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone] | None = None,
        config: dict | None = None,
    ) -> BatchPlanResult:

        cfg = config or ENERGY_CONFIG
        nfzs = no_fly_zones or []
        plan_id = str(uuid.uuid4())
        warnings = []

        if not tasks:
            return BatchPlanResult(
                plan_id=plan_id, routes=[], unassigned_orders=[],
                warnings=["无待配送订单"], statistics={"total_orders": 0, "planned_orders": 0, "drones_used": 0},
            )

        if not drones:
            return BatchPlanResult(
                plan_id=plan_id, routes=[],
                unassigned_orders=[t.order_id for t in tasks],
                warnings=["无可用无人机"],
                statistics={"total_orders": len(tasks), "planned_orders": 0, "drones_used": 0},
            )

        feasible_tasks = []
        unassigned = []
        for task in tasks:
            can_deliver = False
            for drone in drones:
                if task.cargo_weight_kg > drone.max_capacity_kg:
                    continue
                from app.services.advanced_route_planner import check_single_trip_feasibility
                feas = check_single_trip_feasibility(
                    base.pos, task.dest, task.cargo_weight_kg,
                    drone.max_capacity_kg, drone.battery_pct,
                    nfzs, task.cold_chain_type, task.priority, cfg,
                )
                if feas.feasible:
                    can_deliver = True
                    break
            if can_deliver:
                feasible_tasks.append(task)
            else:
                unassigned.append(task.order_id)
                warnings.append(f"订单 {task.order_id} 无法由任何可用无人机完成配送 (超重或超出航程)")

        if not feasible_tasks:
            return BatchPlanResult(
                plan_id=plan_id, routes=[], unassigned_orders=unassigned,
                warnings=warnings,
                statistics={"total_orders": len(tasks), "planned_orders": 0, "drones_used": 0},
            )

        initial_solution = self.clusterer.solve(feasible_tasks, drones)
        optimized_solution = self.alns.optimize(initial_solution, base, nfzs, cfg)
        route_plans = []
        for drone, drone_tasks in optimized_solution:
            if not drone_tasks:
                continue

            stops = [t.dest for t in drone_tasks]
            weights = [t.cargo_weight_kg for t in drone_tasks]

            eval_result = evaluate_multi_stop_route(
                base=base.pos, stops=stops, cargo_weights=weights,
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=nfzs,
                cold_chain_types=[t.cold_chain_type for t in drone_tasks],
                priorities=[t.priority for t in drone_tasks],
                config=cfg,
            )
            waypoints = eval_result["all_waypoints"]
            segments_detail = []
            seg_list = eval_result["segments"]
            cumulative_cargo = sum(weights)
            for idx, seg in enumerate(seg_list):
                segments_detail.append({
                    "from": "base" if idx == 0 else f"order_{drone_tasks[idx - 1].order_id}",
                    "to": f"order_{drone_tasks[idx].order_id}",
                    "distance_m": round(seg.distance_m, 1),
                    "energy_pct": round(seg.energy_pct, 2),
                    "flight_time_min": round(seg.flight_time_min, 2),
                    "cargo_weight_kg": round(cumulative_cargo, 2),
                    "detour": seg.detour,
                })
                if idx < len(weights):
                    cumulative_cargo -= weights[idx]
                    cumulative_cargo = max(0.0, cumulative_cargo)
            ret_seg = eval_result["return_segment"]
            segments_detail.append({
                "from": f"order_{drone_tasks[-1].order_id}",
                "to": "base",
                "distance_m": round(ret_seg.distance_m, 1),
                "energy_pct": round(ret_seg.energy_pct, 2),
                "flight_time_min": round(ret_seg.flight_time_min, 2),
                "cargo_weight_kg": 0.0,
                "detour": ret_seg.detour,
            })

            feasibility = eval_result["feasibility"]
            route_warnings = []
            if not eval_result["feasible"]:
                route_warnings.append(feasibility.message)
                unassigned.extend([t.order_id for t in drone_tasks])
                warnings.append(f"无人机 {drone.drone_id} 的路线电量不足, 相关订单已移至未分配")
                continue

            traj = self.collision_checker.build_trajectory(base.pos, segments_detail, drone.available_time, waypoints)
            collides, c_id = self.collision_checker.check_collision(traj)
            
            delay_minutes = 0.0
            max_delay_attempts = 15
            delay_step = 1.0
            
            while collides and max_delay_attempts > 0:
                delay_minutes += delay_step
                max_delay_attempts -= 1
                
                test_time = drone.available_time + timedelta(minutes=delay_minutes)
                test_traj = self.collision_checker.build_trajectory(base.pos, segments_detail, test_time, waypoints)
                collides, c_id = self.collision_checker.check_collision(test_traj)
                
                if not collides:
                    drone.available_time = test_time
                    traj = test_traj
                    route_warnings.append(f"UTM 碰撞拦截: 预测与机队存在4D轨迹交叉, 自动协商延迟起飞 {delay_minutes} 分钟以脱离冲突区.")
                    break
                    
            if collides:
                route_warnings.append(f"UTM 严重拥堵: 无法协商错开防碰撞时间窗，该班次强制取消。")
                unassigned.extend([t.order_id for t in drone_tasks])
                warnings.append(f"无人机 {drone.drone_id} 的路线由于UTM空域冲突被取消")
                continue
            if traj:
                self.collision_checker.add_trajectory(drone.drone_id, traj)

            route_plans.append(RoutePlan(
                drone_id=drone.drone_id,
                order_ids=[t.order_id for t in drone_tasks],
                order_sequence=[t.order_id for t in drone_tasks],
                base=base.pos,
                waypoints=waypoints,
                segments=segments_detail,
                total_distance_m=round(eval_result["total_distance_m"], 1),
                total_energy_pct=round(eval_result["total_energy_pct"], 2),
                eta_minutes=math.ceil(eval_result["total_time_min"]),
                battery_after_return_pct=round(feasibility.remaining_battery_pct, 1),
                feasible=True,
                takeoff_time=drone.available_time,
                trajectory=traj,
                warnings=route_warnings,
            ))

        planned_ids = set()
        for rp in route_plans:
            planned_ids.update(rp.order_ids)
        final_unassigned = list(set(unassigned) | ({t.order_id for t in tasks} - planned_ids))

        return BatchPlanResult(
            plan_id=plan_id,
            routes=route_plans,
            unassigned_orders=final_unassigned,
            warnings=warnings,
            statistics={
                "total_orders": len(tasks),
                "planned_orders": len(tasks) - len(final_unassigned),
                "unassigned_orders": len(final_unassigned),
                "drones_used": len(route_plans),
                "max_completion_time_min": max((r.eta_minutes for r in route_plans), default=0),
                "total_energy_pct": round(sum(r.total_energy_pct for r in route_plans), 2),
            },
        )

class DynamicRouteModifier:
    def __init__(self, optimizer: RouteOptimizer):
        self.optimizer = optimizer

    def handle_time_modification(
        self, 
        drone: DroneUnit, 
        current_tasks: List[OrderTask], 
        modified_task: OrderTask,
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict
    ) -> Optional[Dict[str, Any]]:
        import copy
        from app.services.advanced_route_planner import evaluate_multi_stop_route
        remaining_tasks = [t for t in current_tasks if t.order_id != modified_task.order_id]
        if not remaining_tasks:
            current_tasks.clear()
            current_tasks.append(modified_task)
            return evaluate_multi_stop_route(
                base=base.pos, stops=[modified_task.dest], cargo_weights=[modified_task.cargo_weight_kg],
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=config,
                cold_chain_types=[modified_task.cold_chain_type], priorities=[modified_task.priority]
            )
            
        old_cost = self.optimizer.alns._total_cost([(drone, current_tasks)], base, no_fly_zones, config)
        solution = [(drone, remaining_tasks)]
        self.optimizer.alns._repair_regret(solution, [modified_task], base, no_fly_zones, config)
        
        new_tasks = solution[0][1]
        new_cost = self.optimizer.alns._total_cost([(drone, new_tasks)], base, no_fly_zones, config)
        
        if new_cost > old_cost + 1000.0:
            return None

        current_tasks.clear()
        current_tasks.extend(new_tasks)
        
        return evaluate_multi_stop_route(
            base=base.pos, stops=[t.dest for t in new_tasks], cargo_weights=[t.cargo_weight_kg for t in new_tasks],
            max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
            no_fly_zones=no_fly_zones, config=config,
            cold_chain_types=[t.cold_chain_type for t in new_tasks], priorities=[t.priority for t in new_tasks]
        )

    def handle_address_modification(
        self,
        drone: DroneUnit,
        current_tasks: List[OrderTask],
        modified_task: OrderTask,
        new_dest: Point,
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict
    ) -> Optional[Dict[str, Any]]:

        import copy
        from app.services.advanced_route_planner import evaluate_multi_stop_route
        from app.utils.geo import haversine_m
        temp_task = copy.deepcopy(modified_task)
        old_dist_estimate = haversine_m(modified_task.dest.lat, modified_task.dest.lng, new_dest.lat, new_dest.lng)
        if old_dist_estimate > 5000: # 如果新旧地址相差超过5公里，大概率激增成本，先快速拦截
             return None

        temp_task.dest = new_dest
        
        temp_tasks = []
        for t in current_tasks:
            if t.order_id == modified_task.order_id:
                temp_tasks.append(temp_task)
            else:
                temp_tasks.append(t)
                
        stops = [t.dest for t in temp_tasks]
        weights = [t.cargo_weight_kg for t in temp_tasks]
        
        eval_result = evaluate_multi_stop_route(
            base=base.pos, stops=stops, cargo_weights=weights,
            max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
            no_fly_zones=no_fly_zones, config=config,
            cold_chain_types=[t.cold_chain_type for t in temp_tasks],
            priorities=[t.priority for t in temp_tasks],
        )

        soc_reserve = config.get("soc_reserve_pct", ENERGY_CONFIG.get("soc_reserve_pct", 20.0))
        remaining_battery = eval_result["feasibility"].remaining_battery_pct if eval_result["feasible"] else 0.0
        
        old_cost = self.optimizer.alns._total_cost([(drone, current_tasks)], base, no_fly_zones, config)
        new_cost = self.optimizer.alns._total_cost([(drone, temp_tasks)], base, no_fly_zones, config) if eval_result["feasible"] else float('inf')
        
        if not eval_result["feasible"] or remaining_battery < soc_reserve or new_cost > old_cost + 1500.0:
            # 原位替换失败，尝试局部移除+重新插入
            remaining_tasks = [t for t in current_tasks if t.order_id != modified_task.order_id]
            if not remaining_tasks:
                return None  # 如果只有这一单且失败了，就真的失败了
            
            solution = [(drone, remaining_tasks)]
            unassigned_pool = [temp_task]
            self.optimizer.alns._repair_regret(solution, unassigned_pool, base, no_fly_zones, config)
            
            # 如果没插进去，池子里还有它
            if unassigned_pool:
                return None
                
            new_tasks = solution[0][1]
            re_cost = self.optimizer.alns._total_cost([(drone, new_tasks)], base, no_fly_zones, config)
            if re_cost > old_cost + 1500.0:
                return None
                
            # 成功插入
            current_tasks.clear()
            current_tasks.extend(new_tasks)
            modified_task.dest = new_dest
            
            # Need to re-evaluate the finally settled tasks to return the result
            return evaluate_multi_stop_route(
                base=base.pos, stops=[t.dest for t in new_tasks], cargo_weights=[t.cargo_weight_kg for t in new_tasks],
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=config,
                cold_chain_types=[t.cold_chain_type for t in new_tasks], priorities=[t.priority for t in new_tasks]
            )

        # 原位替换成功
        current_tasks.clear()
        current_tasks.extend(temp_tasks)
        modified_task.dest = new_dest
        return eval_result


optimizer = RouteOptimizer()
dynamic_modifier = DynamicRouteModifier(optimizer)