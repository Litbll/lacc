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

router = APIRouter(prefix="/routes")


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
        raise HTTPException(status_code=404, detail="Route not found")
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
        raise HTTPException(status_code=404, detail="Order not found")
    if not order.get("drone_id"):
        raise HTTPException(status_code=409, detail="Order not assigned")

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
        raise HTTPException(status_code=404, detail="Drone not found")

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
