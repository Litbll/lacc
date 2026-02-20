from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import desc, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.session import get_db
from app.db.tables import delivery_points, drone_telemetry, drones, orders, route_points, routes
from app.realtime.manager import drone_hub, order_hub
from app.services.route_service import upsert_route
from app.core.security import get_current_admin
from app.services.dispatch_service import dispatch_order, dispatch_batch_orders
from app.services.dynamic_replanner import replanner
router = APIRouter(prefix="/routes")

class BatchPlanRequest(BaseModel):
    order_ids: list[int]
    optimization_mode: str = "default"

class ReplanEventRequest(BaseModel):
    event_type: str  # time_change, address_change
    order_id: int
    new_params: dict

@router.post("/plan")
async def plan_batch(
    payload: BatchPlanRequest,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    """批量规划接口: 传入一批订单ID，返回分配方案"""
    return await dispatch_batch_orders(
        conn, 
        order_ids=payload.order_ids, 
        optimization_mode=payload.optimization_mode
    )

@router.post("/replan-event")
async def replan_event(
    payload: ReplanEventRequest,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    """动态重调度事件接口: 根据由于时间或地址变更触发的事件进行策略评估与重规划"""
    # 1. 载入当前状态
    order_res = await conn.execute(select(orders).where(orders.c.id == payload.order_id))
    order = order_res.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
        
    drone_res = await conn.execute(select(drones).where(drones.c.id == order["drone_id"]))
    drone = drone_res.mappings().first()
    
    current_status = {
        "drone_pos": {"lat": drone["lat"], "lng": drone["lng"]},
        "battery_pct": drone["battery_pct"],
        "order_status": order["status"]
    }
    
    # 2. 评估策略
    evaluation = replanner.evaluate_rescheduling(
        payload.event_type,
        current_status,
        payload.new_params
    )
    return {
        "ok": True,
        "evaluation": jsonable_encoder(evaluation),
        "event_context": payload.new_params
    }

class ReplanRequest(BaseModel):
    dest_lat: float | None = None
    dest_lng: float | None = None
    ship_name: str | None = None
    ship_phone: str | None = None
    ship_city: str | None = None
    ship_district: str | None = None
    ship_detail: str | None = None
    priority: str | None = Field(None, max_length=32)
    reason: str | None = Field(None, max_length=255)
@router.get("/{order_id}")
async def get_route(order_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(routes).where(routes.c.order_id == order_id))
    route = result.mappings().first()
    if not route:
        raise HTTPException(status_code=404, detail="路线不存在")
    pts_result = await conn.execute(
        select(route_points.c.seq, route_points.c.lat, route_points.c.lng)
        .where(route_points.c.route_id == route["id"])
        .order_by(route_points.c.seq)
    )
    pts = pts_result.mappings().all()
    return {"ok": True, "data": jsonable_encoder({**route, "points": pts})}
@router.post("/{order_id}/replan")
async def replan_route(
    order_id: int,
    payload: ReplanRequest,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    order_result = await conn.execute(select(orders).where(orders.c.id == order_id))
    order = order_result.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    if not order.get("drone_id"):
        raise HTTPException(status_code=409, detail="订单尚未分配无人机")
    dest_lat = float(payload.dest_lat or order["ship_lat"])
    dest_lng = float(payload.dest_lng or order["ship_lng"])
    if dest_lat != order["ship_lat"] or dest_lng != order["ship_lng"]:
        updates = {
            "ship_lat": dest_lat,
            "ship_lng": dest_lng,
            "updated_at": datetime.utcnow(),
        }
        if payload.ship_name is not None:
            updates["ship_name"] = payload.ship_name
        if payload.ship_phone is not None:
            updates["ship_phone"] = payload.ship_phone
        if payload.ship_city is not None:
            updates["ship_city"] = payload.ship_city
        if payload.ship_district is not None:
            updates["ship_district"] = payload.ship_district
        if payload.ship_detail is not None:
            updates["ship_detail"] = payload.ship_detail
        await conn.execute(update(orders).where(orders.c.id == order_id).values(**updates))
        order = (await conn.execute(select(orders).where(orders.c.id == order_id))).mappings().first()
    drone_result = await conn.execute(select(drones).where(drones.c.id == order["drone_id"]))
    drone = drone_result.mappings().first()
    if not drone:
        raise HTTPException(status_code=404, detail="无人机不存在")
    telemetry_result = await conn.execute(
        select(drone_telemetry)
        .where(drone_telemetry.c.drone_id == order["drone_id"])
        .order_by(desc(drone_telemetry.c.recorded_at))
        .limit(1)
    )
    telemetry = telemetry_result.mappings().first()
    start_lat = telemetry["lat"] if telemetry else drone.get("lat") or order["ship_lat"]
    start_lng = telemetry["lng"] if telemetry else drone.get("lng") or order["ship_lng"]
    if order.get("origin_delivery_point_id"):
        point_result = await conn.execute(
            select(delivery_points.c.lat, delivery_points.c.lng).where(
                delivery_points.c.id == order["origin_delivery_point_id"]
            )
        )
        point = point_result.mappings().first()
        if point and not telemetry:
            start_lat = point["lat"]
            start_lng = point["lng"]
    route = await upsert_route(
        conn,
        order_id=order_id,
        drone_id=int(order["drone_id"]),
        start_lat=float(start_lat),
        start_lng=float(start_lng),
        dest_lat=dest_lat,
        dest_lng=dest_lng,
        cold_chain_type=str(order.get("cold_chain_type") or ""),
        priority=payload.priority,
    )
    await conn.execute(update(orders).where(orders.c.id == order_id).values(eta_at=route["eta_at"]))
    await order_hub.broadcast(
        str(order_id),
        {
            "type": "route_replanned",
            "order_id": order_id,
            "drone_id": order["drone_id"],
            "route": route,
            "reason": payload.reason,
        },
    )
    await drone_hub.broadcast(
        "fleet",
        {
            "type": "route_update",
            "order_id": order_id,
            "drone_id": order["drone_id"],
            "route": route,
        },
    )
    return {"ok": True, "data": jsonable_encoder(route)}
