from __future__ import annotations
from datetime import datetime, timedelta
from typing import List, Dict, Any
from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.tables import delivery_points, drones, order_items, orders, payments, route_orders
from app.realtime.manager import order_hub
from app.services.drone_service import assign_drone_for_order
from app.services.inventory_service import reserve_for_order
from app.services.route_service import create_route, create_multi_route
from app.services.route_optimizer import optimizer
from app.utils.geo import haversine_m
async def dispatch_batch_orders(
    conn: AsyncConnection,
    *,
    order_ids: List[int],
    optimization_mode: str = "default"
) -> Dict[str, Any]:
    """
    批量调度入口: 实现多机任务分配、路径排序与联合优化
    """
    # 1. 载入并验证订单、无人机、基站
    orders_data = []
    for oid in order_ids:
        o = await load_order(conn, oid)
        if o["status"] not in {"created", "pending", "paid"}:
            continue
        # 获取订单重量 (简化版: 默认 0.5kg)
        o["weight"] = 0.5 
        orders_data.append(o)
        
    if not orders_data:
        raise HTTPException(status_code=400, detail="没有符合待派送条件的订单")

    # 获取可用无人机
    drone_result = await conn.execute(select(drones).where(drones.c.status == "idle"))
    available_drones = [dict(r) for r in drone_result.mappings().all()]
    if not available_drones:
        raise HTTPException(status_code=409, detail="当前没有空闲无人机")

    # 获取基站位置 (以第一个订单关联的配送点为例)
    # 在实际复杂场景下，应根据算法选最优基站
    base_id = orders_data[0].get("origin_delivery_point_id")
    if not base_id:
        # 如果未指定，找最近的活跃配送点
        candidates = await select_delivery_point_candidates(conn, orders_data[0])
        base_id = candidates[0]["id"] if candidates else None
        
    if not base_id:
        raise HTTPException(status_code=400, detail="无法确定起飞基站")
        
    base_res = await conn.execute(select(delivery_points).where(delivery_points.c.id == base_id))
    base_location = dict(base_res.mappings().first())

    # 2. 调用核心算法引擎优化
    # GA + ALNS 混合求解
    plan = optimizer.optimize_batch(orders_data, available_drones, base_location)
    
    # 3. 持久化规划结果
    async with conn.begin_nested():
        # 更新订单状态与关联信息
        for r_data in plan["routes"]:
            drone_id = r_data["drone_id"]
            # 更新无人机状态
            await conn.execute(update(drones).where(drones.c.id == drone_id).values(
                status="busy", updated_at=datetime.utcnow()
            ))
            # 更新订单状态与关联信息
            for oid in r_data["order_ids"]:
                await conn.execute(update(orders).where(orders.c.id == oid).values(
                    status="dispatched",
                    drone_id=drone_id,
                    origin_delivery_point_id=base_id,
                    updated_at=datetime.utcnow()
                ))
        
        # 批量持久化 routes 与 route_points
        dispatch_results = await create_multi_route(conn, plan, base_location)

    # 4. 广播事件
    await order_hub.broadcast("orders", {
        "type": "batch_dispatched",
        "plan_id": plan["plan_id"],
        "summary": f"批量规划完成: 分配 {plan['statistics']['drones_used']} 架无人机送达 {plan['statistics']['planned_orders']} 个订单"
    })

    return {
        "ok": True,
        "plan_id": plan["plan_id"],
        "statistics": plan["statistics"],
        "dispatch_details": dispatch_results
    }
from app.utils.geo import haversine_m
NO_PREPAY_METHODS = {"cod", "cash", "offline"}
MIN_BATTERY_DISPATCH = 20
async def load_order(conn: AsyncConnection, order_id: int) -> dict:
    result = await conn.execute(select(orders).where(orders.c.id == order_id).with_for_update())
    order = result.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return dict(order)
async def ensure_order_paid(conn: AsyncConnection, order: dict) -> None:
    if order["payment_method"] in NO_PREPAY_METHODS:
        return
    if order["status"] == "paid":
        return
    result = await conn.execute(
        select(payments.c.status)
        .where(payments.c.order_id == order["id"])
        .limit(1)
    )
    payment = result.mappings().first()
    if not payment or payment["status"] != "paid":
        raise HTTPException(status_code=409, detail="派遣前需要先支付")
async def select_delivery_point_candidates(conn: AsyncConnection, order: dict) -> list[dict]:
    result = await conn.execute(
        select(delivery_points.c.id, delivery_points.c.name, delivery_points.c.lat, delivery_points.c.lng)
        .where(delivery_points.c.status == "active")
    )
    points = [dict(r) for r in result.mappings().all()]
    if not points:
        return []
    ship_lat = float(order["ship_lat"])
    ship_lng = float(order["ship_lng"])
    for pt in points:
        pt["distance_m"] = haversine_m(float(pt["lat"]), float(pt["lng"]), ship_lat, ship_lng)
    points.sort(key=lambda p: float(p["distance_m"]))
    return points
async def dispatch_order(
    conn: AsyncConnection,
    *,
    order_id: int,
    delivery_point_id: int | None = None,
    source: str = "manual",
) -> dict:
    order = await load_order(conn, order_id)
    if order["status"] not in {"created", "pending", "paid"}:
        raise HTTPException(status_code=409, detail="该订单无法被派遣")
    if order.get("drone_id"):
        raise HTTPException(status_code=409, detail="该订单已分配无人机")
    await ensure_order_paid(conn, order)
    items_result = await conn.execute(
        select(order_items.c.product_id, order_items.c.quantity).where(order_items.c.order_id == order_id)
    )
    items = [dict(r) for r in items_result.mappings().all()]
    if not items:
        raise HTTPException(status_code=409, detail="该订单没有商品")
    if delivery_point_id is not None:
        result = await conn.execute(
            select(delivery_points.c.id, delivery_points.c.name, delivery_points.c.lat, delivery_points.c.lng)
            .where(delivery_points.c.id == delivery_point_id, delivery_points.c.status == "active")
            .limit(1)
        )
        row = result.mappings().first()
        if not row:
            raise HTTPException(status_code=404, detail="配送点不存在或未启用")
        candidates = [dict(row)]
    else:
        candidates = await select_delivery_point_candidates(conn, order)
        if not candidates:
            raise HTTPException(status_code=409, detail="没有可用的配送点")
    selected_point: dict | None = None
    for point in candidates:
        try:
            async with conn.begin_nested():
                await reserve_for_order(conn, delivery_point_id=int(point["id"]), order_id=order_id, items=items)
            selected_point = point
            break
        except ValueError as e:
            if str(e) in {"insufficient_inventory", "reserved_exceeds_on_hand"}:
                continue
            raise
    if not selected_point:
        raise HTTPException(status_code=409, detail="候选配送点库存均不足")
    drone = await assign_drone_for_order(
        conn,
        start_lat=float(selected_point.get("lat") or order["ship_lat"]),
        start_lng=float(selected_point.get("lng") or order["ship_lng"]),
    )
    if not drone:
        raise HTTPException(status_code=409, detail="没有可用的无人机")
    await conn.execute(
        update(orders)
        .where(orders.c.id == order_id)
        .values(
            status="dispatched",
            drone_id=drone["id"],
            origin_delivery_point_id=int(selected_point["id"]),
            updated_at=datetime.utcnow(),
        )
    )
    route = await create_route(
        conn,
        order_id=order_id,
        drone_id=drone["id"],
        start_lat=float(selected_point.get("lat") or drone.get("lat") or order["ship_lat"]),
        start_lng=float(selected_point.get("lng") or drone.get("lng") or order["ship_lng"]),
        dest_lat=float(order["ship_lat"]),
        dest_lng=float(order["ship_lng"]),
        cold_chain_type=str(order.get("cold_chain_type") or ""),
    )
    await conn.execute(
        update(orders)
        .where(orders.c.id == order_id)
        .values(eta_at=datetime.utcnow() + timedelta(minutes=int(route["eta_minutes"])))
    )
    await order_hub.broadcast(
        str(order_id),
        {
            "type": "order_dispatched",
            "order_id": order_id,
            "drone_id": drone["id"],
            "route_id": route["id"],
            "source": source,
        },
    )
    await order_hub.broadcast("orders", {"type": "order_event", "summary": f"订单 {order['order_no']} 已派遣"})
    refreshed = await load_order(conn, order_id)
    return {"order": refreshed, "drone": drone, "route": route}
async def auto_dispatch_ready_orders(conn: AsyncConnection, *, limit: int = 10) -> int:
    idle_count = int(
        (
            await conn.execute(
                select(func.count(drones.c.id)).where(
                    drones.c.status == "idle", drones.c.battery_pct >= MIN_BATTERY_DISPATCH
                )
            )
        ).scalar()
        or 0
    )
    if idle_count <= 0:
        return 0
    limit = min(limit, idle_count)
    result = await conn.execute(
        select(orders.c.id)
        .where(orders.c.status.in_(["created", "pending", "paid"]), orders.c.drone_id.is_(None))
        .order_by(orders.c.created_at.asc())
        .limit(limit)
    )
    order_ids = [int(r[0]) for r in result.all()]
    dispatched = 0
    for oid in order_ids:
        try:
            async with conn.begin_nested():
                await dispatch_order(conn, order_id=oid, delivery_point_id=None, source="auto")
            dispatched += 1
        except HTTPException:
            continue
        except Exception:
            continue
    return dispatched
