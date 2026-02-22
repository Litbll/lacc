from __future__ import annotations
import math
from datetime import datetime, timedelta
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.tables import orders, drones, order_items, products
from app.services.drone_service import assign_drone_for_order
from app.services.route_service import create_batch_route
from app.utils.geo import haversine_m
from app.realtime.manager import order_hub
BATCH_WINDOW_SECONDS = 300  
CLUSTERING_RADIUS_M = 2000.0  
MAX_ORDERS_PER_BATCH = 3
WEIGHT_BUFFER_FACTOR = 1.1
WEIGHT_BUFFER_CONST_KG = 0.1
MIN_BATTERY_FOR_BATCH = 40
class DispatchJob:
    def __init__(self, order_ids: list[int], total_weight: float, points: list[dict], priority: str):
        self.order_ids = order_ids
        self.total_weight = total_weight
        self.points = points  
        self.priority = priority
async def run_scheduling_cycle(conn: AsyncConnection) -> dict:
    """
    Main entry point for the scheduler.
    1. Fetch pending orders.
    2. Cluster them.
    3. Create merged jobs.
    4. Dispatch to drones.
    """
    stmt = (
        select(orders)
        .where(
            orders.c.status.in_(["paid", "pending"]), 
            orders.c.drone_id.is_(None)
        )
        .order_by(orders.c.created_at)
    )
    result = await conn.execute(stmt)
    pending_orders = [dict(r) for r in result.mappings().all()]
    if not pending_orders:
        return {"processed": 0, "dispatched": 0}
    clusters = _cluster_orders(pending_orders)
    jobs: list[DispatchJob] = []
    for cluster in clusters:
        enriched_orders = []
        for o in cluster:
            w = await _calculate_order_weight(conn, o["id"])
            o["calc_weight"] = w
            enriched_orders.append(o)
        created_jobs = _create_jobs_from_cluster(enriched_orders)
        jobs.extend(created_jobs)
    dispatched_count = 0
    jobs.sort(key=lambda j: (j.priority == "urgent", len(j.order_ids)), reverse=True)
    for job in jobs:
        drone = await _find_best_drone_for_job(conn, job)
        if drone:
            await _execute_dispatch(conn, job, drone)
            dispatched_count += 1
    return {"processed": len(pending_orders), "dispatched": dispatched_count}
def _cluster_orders(orders_list: list[dict]) -> list[list[dict]]:
    """
    Simple distance-based clustering.
    Greedy approach: Pick an order, find all neighbors within Radius, group them.
    """
    unassigned = orders_list.copy()
    clusters = []
    while unassigned:
        center = unassigned.pop(0)
        cluster = [center]
        neighbors = []
        for other in unassigned:
            dist = haversine_m(center["ship_lat"], center["ship_lng"], other["ship_lat"], other["ship_lng"])
            if dist <= CLUSTERING_RADIUS_M:
                neighbors.append(other)
        for n in neighbors:
            cluster.append(n)
            unassigned.remove(n)
        clusters.append(cluster)
    return clusters
async def _calculate_order_weight(conn: AsyncConnection, order_id: int) -> float:
    res = await conn.execute(
        select(order_items.c.quantity, products.c.weight)
        .select_from(order_items.join(products, order_items.c.product_id == products.c.id))
        .where(order_items.c.order_id == order_id)
    )
    total = 0.0
    for row in res:
        qty = row[0]
        w = row[1] if row[1] is not None else 0.5
        buffered_w = w * WEIGHT_BUFFER_FACTOR + WEIGHT_BUFFER_CONST_KG
        total += qty * buffered_w
    return total
def _create_jobs_from_cluster(orders_list: list[dict]) -> list[DispatchJob]:
    """
    Split cluster into feasible jobs based on capacity/time.
    For this MVP, we just bundle up to MAX_ORDERS_PER_BATCH if weight allows.
    Optimization: Solve VRP here. Simplified: Sort by distance from center and chunk.
    """
    jobs = []
    orders_list.sort(key=lambda x: x["ship_lat"])
    ASSUMED_CAPACITY_KG = 5.0
    current_batch: list[dict] = []
    current_weight = 0.0
    for order in orders_list:
        if (len(current_batch) < MAX_ORDERS_PER_BATCH and 
            current_weight + order["calc_weight"] <= ASSUMED_CAPACITY_KG):
            current_batch.append(order)
            current_weight += order["calc_weight"]
        else:
            if current_batch:
                jobs.append(_make_job(current_batch))
            current_batch = [order]
            current_weight = order["calc_weight"]
    if current_batch:
        jobs.append(_make_job(current_batch))
    return jobs
def _make_job(batch_orders: list[dict]) -> DispatchJob:
    prio = "normal"
    for o in batch_orders:
        if "urgent" in str(o.get("notes") or "").lower():
            prio = "urgent"
    points = []
    for o in batch_orders:
        points.append({
            "lat": o["ship_lat"],
            "lng": o["ship_lng"],
            "order_id": o["id"]
        })
    total_w = sum(o["calc_weight"] for o in batch_orders)
    return DispatchJob(
        order_ids=[o["id"] for o in batch_orders],
        total_weight=total_w,
        points=points,
        priority=prio
    )
async def _find_best_drone_for_job(conn: AsyncConnection, job: DispatchJob) -> dict | None:
    """
    Score-based matching.
    """
    stmt = select(drones).where(
        drones.c.status == "idle",
        drones.c.battery_pct >= MIN_BATTERY_FOR_BATCH,
        drones.c.payload_capacity_kg >= job.total_weight
    )
    res = await conn.execute(stmt)
    candidates = [dict(r) for r in res.mappings().all()]
    if not candidates:
        return None
    is_heavy = job.total_weight > 2.0
    if is_heavy:
        candidates.sort(key=lambda d: d["battery_pct"], reverse=True)
    else:
        candidates.sort(key=lambda d: d["battery_pct"]) 
    return candidates[0]
async def _execute_dispatch(conn: AsyncConnection, job: DispatchJob, drone: dict):
    await conn.execute(
        update(orders)
        .where(orders.c.id.in_(job.order_ids))
        .values(
            status="dispatched",
            drone_id=drone["id"],
            updated_at=datetime.utcnow()
        )
    )
    start_lat = drone["lat"] if drone["lat"] else 0.0 
    start_lng = drone["lng"] if drone["lng"] else 0.0
    route = await create_batch_route(
        conn,
        order_ids=job.order_ids,
        drone_id=drone["id"],
        start_lat=start_lat,
        start_lng=start_lng,
        stops=job.points
    )
    await conn.execute(
        update(drones)
        .where(drones.c.id == drone["id"])
        .values(status="delivering", last_seen_at=datetime.utcnow()) 
    )
    for oid in job.order_ids:
        await order_hub.broadcast(
            str(oid),
            {
                "type": "order_dispatched",
                "order_id": oid,
                "drone_id": drone["id"],
                "route_id": route["id"],
                "batch_size": len(job.order_ids)
            }
        )
