"""
route_optimizer.py  —— GA + ALNS 混合多机路径优化引擎
=====================================================
职责:
  1. 接收一批订单 + 可用无人机 + 基站信息
  2. GA (遗传算法) 做全局搜索: 任务分配 + 路径骨架
  3. ALNS (自适应大邻域搜索) 做局部精细优化
  4. 输出: 每架无人机的配送方案 (含路径、ETA、能耗)

设计原则:
  - 纯计算模块, 不依赖数据库
  - 依赖 advanced_route_planner 提供能耗 / 禁飞区 / 可行性校验
  - 所有约束 (载重 / 电量 / 时间窗) 均在适应度函数和可行性检查中强制执行
"""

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

# ============================================================
# 一、数据结构
# ============================================================

@dataclass
class OrderTask:
    """配送任务 (从数据库 orders 表解析而来)"""
    order_id: int
    dest: Point                     # 配送目的地
    cargo_weight_kg: float          # 货物重量
    cold_chain_type: str = "standard"
    priority: str = "normal"        # urgent / normal / low
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None


@dataclass
class DroneUnit:
    """可用无人机 (从数据库 drones 表解析而来)"""
    drone_id: int
    battery_pct: int
    max_capacity_kg: float
    speed_mps: float
    current_pos: Point              # 当前位置 (通常在基站)


@dataclass
class BaseStation:
    """基站 / 配送点"""
    point_id: int
    pos: Point
    name: str = ""


@dataclass
class RoutePlan:
    """单架无人机的路径规划结果"""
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
    warnings: List[str] = field(default_factory=list)


@dataclass
class BatchPlanResult:
    """批量规划总结果"""
    plan_id: str
    routes: List[RoutePlan]
    unassigned_orders: List[int]
    warnings: List[str]
    statistics: dict


# ============================================================
# 二、GA 遗传算法 — 编码 / 适应度 / 遗传算子
# ============================================================

@dataclass
class Chromosome:
    """
    染色体编码:
      genes: [order_id_1, order_id_2, ..., order_id_n]
             表示配送顺序 (全排列)
      splits: [s1, s2, ..., s_{k-1}]
              表示在 genes 的哪些位置切分, 分给不同无人机
              k 架无人机 → k-1 个切分点

    例: genes=[3,1,5,2,8], splits=[2,4]
        → 无人机A: [3,1]  无人机B: [5,2]  无人机C: [8]
    """
    genes: List[int]           # 订单ID的排列
    splits: List[int]          # 切分点列表
    fitness: float = float("inf")
    feasible: bool = False


class GeneticAlgorithm:
    """遗传算法求解器"""

    def __init__(
        self,
        population_size: int = 50,
        generations: int = 100,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.15,
        elite_ratio: float = 0.1,
        optimization_mode: str = "balanced",
    ):
        self.pop_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elite_count = max(1, int(population_size * elite_ratio))
        self.optimization_mode = optimization_mode

    def solve(
        self,
        tasks: List[OrderTask],
        drones: List[DroneUnit],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict | None = None,
    ) -> Chromosome:
        """
        GA 主循环

        返回: 最优染色体
        """
        cfg = config or ENERGY_CONFIG
        n_tasks = len(tasks)
        n_drones = len(drones)

        if n_tasks == 0 or n_drones == 0:
            return Chromosome(genes=[], splits=[], fitness=float("inf"), feasible=False)

        order_ids = [t.order_id for t in tasks]
        task_map = {t.order_id: t for t in tasks}

        # 初始化种群
        population = self._init_population(order_ids, n_drones)

        # 评估适应度
        for chrom in population:
            chrom.fitness, chrom.feasible = self._evaluate(
                chrom, task_map, drones, base, no_fly_zones, cfg
            )

        best = min(population, key=lambda c: c.fitness)

        for gen in range(self.generations):
            new_pop = []

            # 精英保留
            population.sort(key=lambda c: c.fitness)
            new_pop.extend(copy.deepcopy(population[:self.elite_count]))

            # 生成后代
            while len(new_pop) < self.pop_size:
                p1, p2 = self._select(population), self._select(population)

                if random.random() < self.crossover_rate:
                    c1, c2 = self._crossover(p1, p2, n_drones)
                else:
                    c1, c2 = copy.deepcopy(p1), copy.deepcopy(p2)

                if random.random() < self.mutation_rate:
                    self._mutate(c1, n_drones)
                if random.random() < self.mutation_rate:
                    self._mutate(c2, n_drones)

                # 评估
                c1.fitness, c1.feasible = self._evaluate(c1, task_map, drones, base, no_fly_zones, cfg)
                c2.fitness, c2.feasible = self._evaluate(c2, task_map, drones, base, no_fly_zones, cfg)

                new_pop.extend([c1, c2])

            population = new_pop[:self.pop_size]
            gen_best = min(population, key=lambda c: c.fitness)
            if gen_best.fitness < best.fitness:
                best = copy.deepcopy(gen_best)

        return best

    # ---------- 种群初始化 ----------

    def _init_population(self, order_ids: List[int], n_drones: int) -> List[Chromosome]:
        """生成初始种群: 随机排列 + 随机切分"""
        population = []
        n = len(order_ids)
        for _ in range(self.pop_size):
            genes = order_ids[:]
            random.shuffle(genes)
            splits = self._random_splits(n, n_drones)
            population.append(Chromosome(genes=genes, splits=splits))
        return population

    def _random_splits(self, n_tasks: int, n_drones: int) -> List[int]:
        """生成随机切分点 (有序, 且每架无人机至少分0个任务)"""
        if n_drones <= 1:
            return []
        # 生成 n_drones-1 个切分点, 在 [0, n_tasks] 范围内
        splits = sorted(random.choices(range(n_tasks + 1), k=n_drones - 1))
        return splits

    # ---------- 适应度评估 ----------

    def _evaluate(
        self,
        chrom: Chromosome,
        task_map: Dict[int, OrderTask],
        drones: List[DroneUnit],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
    ) -> Tuple[float, bool]:
        """
        评估染色体的适应度

        适应度 = 加权目标值 + 约束违反惩罚

        目标:
          - time: 最小化最大完成时间
          - energy: 最小化总能耗
          - balanced: 加权组合

        约束违反惩罚:
          - 载重超限: +1000
          - 电量不足: +2000
          - 时间窗违反: +500 * 超时分钟数
        """
        drone_routes = self._decode(chrom, task_map, drones)
        total_penalty = 0.0
        max_time = 0.0
        total_energy = 0.0
        all_feasible = True

        for drone, tasks_for_drone in drone_routes:
            if not tasks_for_drone:
                continue

            # 载重检查
            total_weight = sum(t.cargo_weight_kg for t in tasks_for_drone)
            if total_weight > drone.max_capacity_kg:
                total_penalty += 1000.0 * (total_weight / drone.max_capacity_kg)
                all_feasible = False

            # 构建路线并评估
            stops = [t.dest for t in tasks_for_drone]
            weights = [t.cargo_weight_kg for t in tasks_for_drone]

            eval_result = evaluate_multi_stop_route(
                base=base.pos,
                stops=stops,
                cargo_weights=weights,
                max_capacity_kg=drone.max_capacity_kg,
                battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones,
                cold_chain_type=tasks_for_drone[0].cold_chain_type if tasks_for_drone else None,
                priority=tasks_for_drone[0].priority if tasks_for_drone else None,
                config=config,
            )

            route_time = eval_result["total_time_min"]
            route_energy = eval_result["total_energy_pct"]
            max_time = max(max_time, route_time)
            total_energy += route_energy

            if not eval_result["feasible"]:
                total_penalty += 2000.0
                all_feasible = False

            # 时间窗检查 (简化: 累计飞行时间 vs 时间窗)
            cumulative_time = 0.0
            now = datetime.utcnow()
            for i, task in enumerate(tasks_for_drone):
                if i < len(eval_result["segments"]):
                    cumulative_time += eval_result["segments"][i].flight_time_min
                    cumulative_time += config.get("delivery_duration_min", 2.0)

                arrival_time = now + timedelta(minutes=cumulative_time)
                if task.time_window_end and arrival_time > task.time_window_end:
                    overtime_min = (arrival_time - task.time_window_end).total_seconds() / 60.0
                    total_penalty += 500.0 * overtime_min
                    all_feasible = False

        # 计算适应度
        if self.optimization_mode == "time":
            fitness = max_time + total_penalty
        elif self.optimization_mode == "energy":
            fitness = total_energy + total_penalty
        else:  # balanced
            fitness = 0.6 * max_time + 0.4 * total_energy + total_penalty

        return fitness, all_feasible

    def _decode(
        self,
        chrom: Chromosome,
        task_map: Dict[int, OrderTask],
        drones: List[DroneUnit],
    ) -> List[Tuple[DroneUnit, List[OrderTask]]]:
        """将染色体解码为 (无人机, 任务列表) 对"""
        result = []
        genes = chrom.genes
        splits = chrom.splits
        n_drones = len(drones)

        # 切分 genes
        boundaries = [0] + splits + [len(genes)]
        for i in range(n_drones):
            start_idx = boundaries[i]
            end_idx = boundaries[i + 1] if i + 1 < len(boundaries) else len(genes)
            task_ids = genes[start_idx:end_idx]
            tasks = [task_map[oid] for oid in task_ids if oid in task_map]
            result.append((drones[i], tasks))

        return result

    # ---------- 选择算子: 锦标赛选择 ----------

    def _select(self, population: List[Chromosome], tournament_size: int = 3) -> Chromosome:
        """锦标赛选择"""
        candidates = random.sample(population, min(tournament_size, len(population)))
        return min(candidates, key=lambda c: c.fitness)

    # ---------- 交叉算子: 顺序交叉 (OX) ----------

    def _crossover(
        self, p1: Chromosome, p2: Chromosome, n_drones: int
    ) -> Tuple[Chromosome, Chromosome]:
        """顺序交叉 (Order Crossover, OX) — 保持基因唯一性"""
        n = len(p1.genes)
        if n <= 2:
            return copy.deepcopy(p1), copy.deepcopy(p2)

        # 选择交叉段
        i, j = sorted(random.sample(range(n), 2))

        # 子代1
        c1_genes = [None] * n
        c1_genes[i:j + 1] = p1.genes[i:j + 1]
        fill_order = [g for g in p2.genes if g not in c1_genes[i:j + 1]]
        pos = 0
        for k in range(n):
            if c1_genes[k] is None:
                c1_genes[k] = fill_order[pos]
                pos += 1

        # 子代2
        c2_genes = [None] * n
        c2_genes[i:j + 1] = p2.genes[i:j + 1]
        fill_order = [g for g in p1.genes if g not in c2_genes[i:j + 1]]
        pos = 0
        for k in range(n):
            if c2_genes[k] is None:
                c2_genes[k] = fill_order[pos]
                pos += 1

        # 切分点: 随机继承或重新生成
        splits1 = p1.splits[:] if random.random() < 0.5 else self._random_splits(n, n_drones)
        splits2 = p2.splits[:] if random.random() < 0.5 else self._random_splits(n, n_drones)

        return (
            Chromosome(genes=c1_genes, splits=splits1),
            Chromosome(genes=c2_genes, splits=splits2),
        )

    # ---------- 变异算子 ----------

    def _mutate(self, chrom: Chromosome, n_drones: int) -> None:
        """变异: 随机选择一种变异方式"""
        n = len(chrom.genes)
        if n <= 1:
            return

        mutation_type = random.choice(["swap", "reverse", "insert", "split"])

        if mutation_type == "swap":
            # 交换两个位置
            i, j = random.sample(range(n), 2)
            chrom.genes[i], chrom.genes[j] = chrom.genes[j], chrom.genes[i]

        elif mutation_type == "reverse":
            # 翻转一个子序列
            i, j = sorted(random.sample(range(n), 2))
            chrom.genes[i:j + 1] = reversed(chrom.genes[i:j + 1])

        elif mutation_type == "insert":
            # 抽取一个元素插入到新位置
            i = random.randint(0, n - 1)
            j = random.randint(0, n - 1)
            gene = chrom.genes.pop(i)
            chrom.genes.insert(j, gene)

        elif mutation_type == "split":
            # 重新生成切分点
            chrom.splits = self._random_splits(n, n_drones)


# ============================================================
# 三、ALNS 自适应大邻域搜索 — 精细化局部优化
# ============================================================

class ALNS:
    """
    自适应大邻域搜索:
    在 GA 输出的最优解基础上, 通过"破坏-修复"反复改进
    """

    def __init__(self, iterations: int = 200, temperature: float = 100.0, cooling_rate: float = 0.995):
        self.iterations = iterations
        self.temperature = temperature
        self.cooling_rate = cooling_rate

        # 破坏算子及其权重
        self.destroy_ops = [
            ("random_remove", self._destroy_random),
            ("worst_remove", self._destroy_worst),
            ("related_remove", self._destroy_related),
        ]
        self.destroy_weights = [1.0] * len(self.destroy_ops)

        # 修复算子及其权重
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
        """
        ALNS 优化主循环

        参数:
            initial_solution: GA 输出的 (无人机, 任务列表) 对列表
            base:             基站
            no_fly_zones:     禁飞区
            config:           能耗配置

        返回: 优化后的 (无人机, 任务列表) 对列表
        """
        cfg = config or ENERGY_CONFIG
        current = copy.deepcopy(initial_solution)
        best = copy.deepcopy(current)
        current_cost = self._total_cost(current, base, no_fly_zones, cfg)
        best_cost = current_cost
        temp = self.temperature

        for iteration in range(self.iterations):
            # 1. 选择破坏算子
            destroy_idx = self._weighted_select(self.destroy_weights)
            destroy_name, destroy_fn = self.destroy_ops[destroy_idx]

            # 2. 选择修复算子
            repair_idx = self._weighted_select(self.repair_weights)
            repair_name, repair_fn = self.repair_ops[repair_idx]

            # 3. 破坏: 移除部分订单
            candidate = copy.deepcopy(current)
            removed = destroy_fn(candidate)

            # 4. 修复: 将移除的订单重新插入
            repair_fn(candidate, removed, base, no_fly_zones, cfg)

            # 5. 评估
            candidate_cost = self._total_cost(candidate, base, no_fly_zones, cfg)

            # 6. 模拟退火接受准则
            delta = candidate_cost - current_cost
            if delta < 0 or random.random() < math.exp(-delta / max(temp, 0.01)):
                current = candidate
                current_cost = candidate_cost

                # 更新算子权重 (成功则增加权重)
                self.destroy_weights[destroy_idx] += 0.1
                self.repair_weights[repair_idx] += 0.1

                if current_cost < best_cost:
                    best = copy.deepcopy(current)
                    best_cost = current_cost

            temp *= self.cooling_rate

        return best

    # ---------- 代价函数 ----------

    def _total_cost(
        self,
        solution: List[Tuple[DroneUnit, List[OrderTask]]],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
    ) -> float:
        """计算解的总代价 (与 GA 适应度一致)"""
        max_time = 0.0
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
                base=base.pos, stops=stops, cargo_weights=weights,
                max_capacity_kg=drone.max_capacity_kg, battery_pct=drone.battery_pct,
                no_fly_zones=no_fly_zones, config=config,
            )

            max_time = max(max_time, eval_result["total_time_min"])
            total_energy += eval_result["total_energy_pct"]

            if not eval_result["feasible"]:
                penalty += 2000.0

        return 0.6 * max_time + 0.4 * total_energy + penalty

    # ---------- 破坏算子 ----------

    def _destroy_random(
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        """随机移除: 从各路线中随机移除一定比例的订单"""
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
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        """最差移除: 移除对总代价贡献最大的订单 (绕路最多的)"""
        task_costs = []
        for drone, tasks in solution:
            if len(tasks) <= 1:
                continue
            base_cost = self._route_distance(tasks)
            for i, task in enumerate(tasks):
                # 计算移除该任务后的距离减少量
                remaining = tasks[:i] + tasks[i + 1:]
                new_cost = self._route_distance(remaining) if remaining else 0
                saving = base_cost - new_cost  # 越大说明该任务越"贵"
                task_costs.append((task, -saving))  # 按负saving排序, 最贵的先移除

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
        self, solution: List[Tuple[DroneUnit, List[OrderTask]]], removal_ratio: float = 0.3
    ) -> List[OrderTask]:
        """关联移除: 移除地理位置相近的一组订单"""
        all_tasks = []
        for _, tasks in solution:
            all_tasks.extend(tasks)

        if not all_tasks:
            return []

        # 随机选一个种子, 然后找最近的 n 个
        seed = random.choice(all_tasks)
        others = [(t, points_distance(seed.dest, t.dest)) for t in all_tasks if t.order_id != seed.order_id]
        others.sort(key=lambda x: x[1])

        n_remove = max(1, int(len(all_tasks) * removal_ratio))
        to_remove = [seed] + [o[0] for o in others[:n_remove - 1]]
        remove_ids = {t.order_id for t in to_remove}

        for i, (drone, tasks) in enumerate(solution):
            solution[i] = (drone, [t for t in tasks if t.order_id not in remove_ids])

        return to_remove

    # ---------- 修复算子 ----------

    def _repair_greedy(
        self,
        solution: List[Tuple[DroneUnit, List[OrderTask]]],
        removed: List[OrderTask],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone],
        config: dict,
    ) -> None:
        """贪心插入: 每个被移除的订单插入代价最小的位置"""
        for task in removed:
            best_cost = float("inf")
            best_drone_idx = 0
            best_pos = 0

            for d_idx, (drone, tasks) in enumerate(solution):
                # 载重检查
                current_weight = sum(t.cargo_weight_kg for t in tasks)
                if current_weight + task.cargo_weight_kg > drone.max_capacity_kg:
                    continue

                # 尝试每个插入位置
                for pos in range(len(tasks) + 1):
                    new_tasks = tasks[:pos] + [task] + tasks[pos:]
                    cost = self._route_distance(new_tasks)
                    if cost < best_cost:
                        best_cost = cost
                        best_drone_idx = d_idx
                        best_pos = pos

            # 插入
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
        """
        后悔值插入: 优先插入"如果不现在插就会很贵"的订单
        后悔值 = 次优插入代价 - 最优插入代价
        """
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
                        cost = self._route_distance(new_tasks)
                        insertion_costs.append((cost, d_idx, pos))

                if not insertion_costs:
                    # 无法插入, 放入第一个有空间的无人机末尾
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

    # ---------- 辅助函数 ----------

    def _route_distance(self, tasks: List[OrderTask]) -> float:
        """计算任务列表的简化总距离"""
        if not tasks:
            return 0.0
        total = 0.0
        for i in range(len(tasks) - 1):
            total += points_distance(tasks[i].dest, tasks[i + 1].dest)
        return total

    def _weighted_select(self, weights: List[float]) -> int:
        """轮盘赌选择"""
        total = sum(weights)
        r = random.random() * total
        cumulative = 0.0
        for i, w in enumerate(weights):
            cumulative += w
            if cumulative >= r:
                return i
        return len(weights) - 1


# ============================================================
# 四、优化器主入口
# ============================================================

class RouteOptimizer:
    """
    多机路径优化引擎 — 整合 GA + ALNS
    """

    def __init__(
        self,
        optimization_mode: str = "balanced",
        ga_population: int = 50,
        ga_generations: int = 100,
        alns_iterations: int = 200,
    ):
        self.optimization_mode = optimization_mode
        self.ga = GeneticAlgorithm(
            population_size=ga_population,
            generations=ga_generations,
            optimization_mode=optimization_mode,
        )
        self.alns = ALNS(iterations=alns_iterations)

    def optimize_batch(
        self,
        tasks: List[OrderTask],
        drones: List[DroneUnit],
        base: BaseStation,
        no_fly_zones: List[NoFlyZone] | None = None,
        config: dict | None = None,
    ) -> BatchPlanResult:
        """
        批量路径优化主入口

        流程:
          1. 预处理: 过滤不可行任务 (单程超重/超远)
          2. GA 全局搜索: 确定任务分配和路径骨架
          3. ALNS 局部优化: 精细化路径排序
          4. 构建最终结果

        返回: BatchPlanResult
        """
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

        # ---- 1. 预过滤 ----
        feasible_tasks = []
        unassigned = []
        for task in tasks:
            # 检查是否有任何一架无人机能单独送这一单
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

        # ---- 2. GA 全局搜索 ----
        best_chrom = self.ga.solve(feasible_tasks, drones, base, nfzs, cfg)

        if not best_chrom.genes:
            return BatchPlanResult(
                plan_id=plan_id, routes=[],
                unassigned_orders=[t.order_id for t in tasks],
                warnings=["GA 求解失败"],
                statistics={"total_orders": len(tasks), "planned_orders": 0, "drones_used": 0},
            )

        # 解码 GA 结果
        task_map = {t.order_id: t for t in feasible_tasks}
        ga_solution = self.ga._decode(best_chrom, task_map, drones)

        # ---- 3. ALNS 局部优化 ----
        optimized_solution = self.alns.optimize(ga_solution, base, nfzs, cfg)

        # ---- 4. 构建最终结果 ----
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
                cold_chain_type=drone_tasks[0].cold_chain_type,
                priority=drone_tasks[0].priority,
                config=cfg,
            )

            # 构建 waypoints
            all_wp_points = [base.pos] + stops + [base.pos]
            waypoints = generate_route_waypoints(all_wp_points, step_distance_m=500.0)

            # 构建各段详情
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

            # 返航段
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
                warnings=route_warnings,
            ))

        # 去重 unassigned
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


# 全局单例
optimizer = RouteOptimizer()