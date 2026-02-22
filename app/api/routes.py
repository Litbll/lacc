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
    order_res = await conn.execute(select(orders).where(orders.c.id == payload.order_id))
    order_row = order_res.mappings().first()
    if not order_row:
        raise HTTPException(status_code=404, detail="订单不存在")
    order_dict = dict(order_row)
        
    drone_res = await conn.execute(select(drones).where(drones.c.id == order_dict["drone_id"]))
    drone_row = drone_res.mappings().first()
    if not drone_row:
        raise HTTPException(status_code=404, detail="无人机不存在")
    drone_dict = dict(drone_row)
    
    current_status = {
        "drone_pos": {"lat": drone_dict["lat"], "lng": drone_dict["lng"]},
        "battery_pct": drone_dict["battery_pct"],
        "order_status": order_dict["status"]
    }

    evaluation = {
        "event_type": payload.event_type,
        "feasible": False,
        "reason": "API endpoint for evaluate_rescheduling is not fully implemented for partial context.",
        "strategies": []
    }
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
    order_row = order_result.mappings().first()
    if not order_row:
        raise HTTPException(status_code=404, detail="订单不存在")
    order_dict = dict(order_row)

    if not order_dict.get("drone_id"):
        raise HTTPException(status_code=409, detail="订单尚未分配无人机")
    dest_lat = float(payload.dest_lat or order_dict["ship_lat"])
    dest_lng = float(payload.dest_lng or order_dict["ship_lng"])
    
    if dest_lat != order_dict["ship_lat"] or dest_lng != order_dict["ship_lng"]:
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
        order_row2 = (await conn.execute(select(orders).where(orders.c.id == order_id))).mappings().first()
        if not order_row2:
            raise HTTPException(status_code=404, detail="订单不存在")
        order_dict = dict(order_row2)
        
    drone_result = await conn.execute(select(drones).where(drones.c.id == order_dict["drone_id"]))
    drone_row = drone_result.mappings().first()
    if not drone_row:
        raise HTTPException(status_code=404, detail="无人机不存在")
    drone_dict = dict(drone_row)
        
    telemetry_result = await conn.execute(
        select(drone_telemetry)
        .where(drone_telemetry.c.drone_id == order_dict["drone_id"])
        .order_by(desc(drone_telemetry.c.recorded_at))
        .limit(1)
    )
    telemetry_row = telemetry_result.mappings().first()
    telemetry_dict = dict(telemetry_row) if telemetry_row else None
    
    start_lat = telemetry_dict["lat"] if telemetry_dict else drone_dict.get("lat") or order_dict["ship_lat"]
    start_lng = telemetry_dict["lng"] if telemetry_dict else drone_dict.get("lng") or order_dict["ship_lng"]
    
    if order_dict.get("origin_delivery_point_id"):
        point_result = await conn.execute(
            select(delivery_points.c.lat, delivery_points.c.lng).where(
                delivery_points.c.id == order_dict["origin_delivery_point_id"]
            )
        )
        point_row = point_result.mappings().first()
        if point_row and not telemetry_dict:
            start_lat = point_row["lat"]
            start_lng = point_row["lng"]
            
    route = await upsert_route(
        conn,
        order_id=order_id,
        drone_id=int(order_dict["drone_id"]),
        start_lat=float(start_lat),
        start_lng=float(start_lng),
        dest_lat=dest_lat,
        dest_lng=dest_lng,
        cold_chain_type=str(order_dict.get("cold_chain_type") or ""),
        priority=payload.priority,
    )
    await conn.execute(update(orders).where(orders.c.id == order_id).values(eta_at=route["eta_at"]))
    await order_hub.broadcast(
        str(order_id),
        {
            "type": "route_replanned",
            "order_id": order_id,
            "drone_id": order_dict["drone_id"],
            "route": route,
            "reason": payload.reason,
        },
    )
    await drone_hub.broadcast(
        "fleet",
        {
            "type": "route_update",
            "order_id": order_id,
            "drone_id": order_dict["drone_id"],
            "route": route,
        },
    )
    return {"ok": True, "data": jsonable_encoder(route)}
