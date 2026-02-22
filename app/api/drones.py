from datetime import datetime
from typing import cast, Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import desc, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.session import get_db
from app.db.tables import drone_telemetry, drones, orders
from app.schemas.drone import DroneCreate, DroneUpdate, TelemetryCreate, ManualDispatch
from app.core.rbac import require_permissions
from app.services.cold_chain_service import check_temperature
from app.realtime.manager import drone_hub, order_hub
router = APIRouter(prefix="/drones")
@router.get("")
async def list_drones(
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:read"])),
) -> dict:
    result = await conn.execute(select(drones))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}
@router.post("")
async def create_drone(
    payload: DroneCreate,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:create"])),
) -> dict:
    now = datetime.utcnow()
    values = payload.model_dump()
    values["created_at"] = now
    values["updated_at"] = now
    values["last_seen_at"] = None
    try:
        result = await conn.execute(insert(drones).values(**values))
    except Exception:
        raise HTTPException(status_code=400, detail="无人机编号可能已存在")
    drone_id = int(result.lastrowid)
    row = (await conn.execute(select(drones).where(drones.c.id == drone_id))).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}
@router.get("/{drone_id}")
async def get_drone(
    drone_id: int,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:read"])),
) -> dict:
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    drone = result.mappings().first()
    if not drone:
        raise HTTPException(status_code=404, detail="无人机不存在")
    return {"ok": True, "data": jsonable_encoder(drone)}
@router.patch("/{drone_id}")
async def update_drone(
    drone_id: int,
    payload: DroneUpdate,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:update"])),
) -> dict:
    result = await conn.execute(select(drones.c.id).where(drones.c.id == drone_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="无人机不存在")
    values = payload.model_dump(exclude_none=True)
    values["last_seen_at"] = datetime.utcnow()
    await conn.execute(update(drones).where(drones.c.id == drone_id).values(**values))
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
@router.post("/{drone_id}/telemetry")
async def add_telemetry(
    drone_id: int, payload: TelemetryCreate, conn: AsyncConnection = Depends(get_db)
) -> dict:
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    drone = result.mappings().first()
    if not drone:
        raise HTTPException(status_code=404, detail="无人机不存在")
    telemetry_payload = {
        "drone_id": drone_id,
        "order_id": payload.order_id,
        "lat": payload.lat,
        "lng": payload.lng,
        "altitude_m": payload.altitude_m,
        "speed_mps": payload.speed_mps,
        "battery_pct": payload.battery_pct,
        "temperature_c": payload.temperature_c,
        "humidity_pct": payload.humidity_pct,
        "recorded_at": payload.recorded_at,
    }
    result = await conn.execute(insert(drone_telemetry).values(**telemetry_payload))
    telemetry_payload["id"] = result.lastrowid
    drone_update = {
        "lat": payload.lat,
        "lng": payload.lng,
        "altitude_m": payload.altitude_m,
        "speed_mps": payload.speed_mps,
        "battery_pct": payload.battery_pct,
        "last_seen_at": payload.recorded_at,
    }
    
    # Simple metric addition: assume dt (approx 5s) to rough-estimate added distance
    # Every delivery cycle (switch from in_flight to delivering) could bump cycle count - handled elsewhere
    if payload.speed_mps > 0:
        added_distance = payload.speed_mps * 5.0 # assuming 5s telemetry ticks
        drone_update["total_flight_distance_m"] = drone.get("total_flight_distance_m", 0.0) + added_distance

    if payload.order_id:
        drone_update["status"] = "in_flight"
    
    # Asset Health prediction flag
    temp_dist = drone_update.get("total_flight_distance_m") or drone.get("total_flight_distance_m")
    total_dist: float = float(cast(Any, temp_dist)) if temp_dist is not None else 0.0
    temp_cycles = drone.get("flight_cycles")
    cycles: int = int(cast(Any, temp_cycles)) if temp_cycles is not None else 0
    if total_dist > 500000.0 or cycles > 1000:
        drone_update["status"] = "maintenance"
        
    # 30% 低电量预警与禁飞锁定
    if payload.battery_pct < 30:
        if drone_update.get("status", drone.get("status")) == "idle":
            drone_update["status"] = "charging"  # 强制切为充电状态，防止被调度
        # 发送全局系统级警告
        await drone_hub.broadcast(
            "fleet", 
            {
                "type": "battery_warning", 
                "drone_id": drone_id, 
                "battery_pct": payload.battery_pct, 
                "message": f"无人机 {drone.get('drone_code', drone_id)} 电量低于30% ({payload.battery_pct}%)，已触发安全预警与调度隔离"
            }
        )

    await conn.execute(update(drones).where(drones.c.id == drone_id).values(**drone_update))
    await drone_hub.broadcast(
        "fleet",
        {
            "type": "telemetry",
            "drone_id": drone_id,
            "payload": jsonable_encoder(telemetry_payload),
        },
    )
    if payload.order_id:
        order_result = await conn.execute(select(orders).where(orders.c.id == payload.order_id))
        order = order_result.mappings().first()
        alert = (
            await check_temperature(conn, payload.order_id, order["cold_chain_type"], payload.temperature_c)
            if order
            else None
        )
        await order_hub.broadcast(
            str(payload.order_id),
            {
                "type": "tracking_update",
                "order_id": payload.order_id,
                "telemetry": jsonable_encoder(telemetry_payload),
                "alert": jsonable_encoder(alert) if alert else None,
            },
        )
    return {"ok": True, "data": jsonable_encoder(telemetry_payload)}
@router.get("/{drone_id}/telemetry")
async def list_telemetry(
    drone_id: int,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:read"])),
) -> dict:
    result = await conn.execute(
        select(drone_telemetry)
        .where(drone_telemetry.c.drone_id == drone_id)
        .order_by(desc(drone_telemetry.c.recorded_at))
        .limit(50)
    )
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}

@router.get("/{drone_id}/active-route")
async def get_active_route(
    drone_id: int,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:read"])),
) -> dict:
    from app.db.tables import routes, route_points
    # Find the most recent active route for this drone
    result = await conn.execute(
        select(routes)
        .where(routes.c.drone_id == drone_id, routes.c.status.in_(["planned", "replanned", "dispatched", "in_transit", "returning"]))
        .order_by(desc(routes.c.created_at))
    )
    route = result.mappings().first()
    if not route:
        return {"ok": True, "data": None}
        
    pts_result = await conn.execute(
        select(route_points.c.seq, route_points.c.lat, route_points.c.lng)
        .where(route_points.c.route_id == route["id"])
        .order_by(route_points.c.seq)
    )
    pts = pts_result.mappings().all()
    return {"ok": True, "data": jsonable_encoder({**route, "points": pts})}
@router.post("/{drone_id}/manual-dispatch")
async def manual_dispatch(
    drone_id: int,
    payload: ManualDispatch,
    conn: AsyncConnection = Depends(get_db),
    _ctx=Depends(require_permissions(["drone:update"])),
) -> dict:
    result = await conn.execute(select(drones).where(drones.c.id == drone_id))
    drone = result.mappings().first()
    if not drone:
        raise HTTPException(status_code=404, detail="无人机不存在")
    now = datetime.utcnow()
    order_no = f"MANUAL_{drone_id}_{int(now.timestamp())}"
    manual_order = {
        "order_no": order_no,
        "user_id": 1,  
        "drone_id": drone_id,
        "status": "dispatched",
        "cold_chain_type": "none",
        "payment_method": "offline",
        "delivery_fee": 0,
        "discount_amount": 0,
        "total_price": 0,
        "ship_name": "Manual Mission",
        "ship_phone": "000000",
        "ship_city": "N/A",
        "ship_district": "N/A",
        "ship_detail": "Manual Target",
        "ship_lat": payload.lat,
        "ship_lng": payload.lng,
        "created_at": now,
        "updated_at": now,
    }
    order_res = await conn.execute(insert(orders).values(**manual_order))
    order_id = int(order_res.lastrowid)
    from app.services.route_service import upsert_route
    route_data = await upsert_route(
        conn,
        order_id=order_id,
        drone_id=drone_id,
        start_lat=drone["lat"] or payload.lat,
        start_lng=drone["lng"] or payload.lng,
        dest_lat=payload.lat,
        dest_lng=payload.lng,
        cold_chain_type="none"
    )
    update_vals = {
        "status": "in_flight",
        "updated_at": now
    }
    if payload.altitude_m is not None:
        update_vals["altitude_m"] = payload.altitude_m
    if payload.speed_mps is not None:
        update_vals["speed_mps"] = payload.speed_mps
    await conn.execute(update(drones).where(drones.c.id == drone_id).values(**update_vals))
    await order_hub.broadcast(
        "orders",
        {
            "type": "order_event",
            "summary": f"无人机 {drone['drone_code']} 已手动指派至目标坐标 ({payload.lat}, {payload.lng})"
        }
    )
    return {
        "ok": True,
        "data": {
            "order_id": order_id,
            "route_id": route_data["id"],
            "drone_code": drone["drone_code"]
        }
    }
