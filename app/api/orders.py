from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import desc, insert, select, update, func
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin, get_current_user
from app.db.session import get_db
from app.db.tables import (
    cold_chain_alerts,
    addresses,
    delivery_points,
    drone_telemetry,
    drones,
    feedback,
    membership_ledger,
    membership_tiers,
    memberships,
    order_items,
    orders,
    payments,
    products,
    route_points,
    routes,
    users,
)
from app.schemas.feedback import FeedbackCreate
from app.schemas.order import OrderCreateRequest, OrderStatusUpdate, TrackingUpdateRequest, OrderDeliveryProof
from app.services.appointment_service import reserve_slot
from app.services.cold_chain_service import check_temperature
from app.services.drone_service import update_drone_status
from app.services.dispatch_service import dispatch_order as dispatch_order_service
from app.services.inventory_service import confirm_out_for_order, release_for_order, reserve_for_order
from app.services.order_service import create_order
from app.services.route_service import create_route, upsert_route
from app.realtime.manager import order_hub
from app.utils.geo import haversine_m

router = APIRouter(prefix="/orders")
NO_PREPAY_METHODS = {"cod", "cash", "offline"}


def quarter_start(dt: datetime) -> datetime:
    month = ((dt.month - 1) // 3) * 3 + 1
    return datetime(dt.year, month, 1)


async def refresh_membership(conn: AsyncConnection, user_id: int) -> dict:
    now = datetime.utcnow()
    q_start = quarter_start(now)

    spend = float(
        (
            await conn.execute(
                select(func.sum(orders.c.total_price)).where(
                    orders.c.user_id == user_id,
                    orders.c.status == "delivered",
                    orders.c.updated_at >= q_start,
                )
            )
        ).scalar()
        or 0.0
    )

    points = int(
        (
            await conn.execute(
                select(func.sum(membership_ledger.c.points_change)).where(membership_ledger.c.user_id == user_id)
            )
        ).scalar()
        or 0
    )

    tiers_result = await conn.execute(
        select(membership_tiers).order_by(membership_tiers.c.quarter_spend_threshold.asc())
    )
    tiers = tiers_result.mappings().all()
    tier_code = tiers[0]["code"] if tiers else "tier_1"
    for t in tiers:
        if spend >= float(t["quarter_spend_threshold"]):
            tier_code = t["code"]

    existing = (await conn.execute(select(memberships).where(memberships.c.user_id == user_id))).mappings().first()
    if existing:
        await conn.execute(
            update(memberships)
            .where(memberships.c.user_id == user_id)
            .values(tier=tier_code, points=points, annual_spend=spend, updated_at=datetime.utcnow())
        )
    else:
        await conn.execute(
            insert(memberships).values(
                user_id=user_id,
                tier=tier_code,
                points=points,
                annual_spend=spend,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
        )
    row = (await conn.execute(select(memberships).where(memberships.c.user_id == user_id))).mappings().first()
    return dict(row) if row else {}


async def load_order(conn: AsyncConnection, order_id: int) -> dict:
    result = await conn.execute(select(orders).where(orders.c.id == order_id))
    order = result.mappings().first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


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
        raise HTTPException(status_code=409, detail="Payment required before dispatch")


@router.get("")
async def list_orders(
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["order:read"])),
) -> dict:
    query = select(orders)
    if status:
        query = query.where(orders.c.status == status)
    result = await conn.execute(query.order_by(desc(orders.c.created_at)).offset(offset).limit(limit))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}


@router.get("/me")
async def list_my_orders(
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
    current_user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = select(orders).where(orders.c.user_id == current_user["id"])
    if status:
        query = query.where(orders.c.status == status)
    result = await conn.execute(query.order_by(desc(orders.c.created_at)).offset(offset).limit(limit))
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}


@router.get("/me/{order_id}")
async def get_my_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    order = await load_order(conn, order_id)
    if int(order["user_id"]) != int(current_user["id"]):
        raise HTTPException(status_code=404, detail="Order not found")
    items_result = await conn.execute(
        select(order_items)
        .where(order_items.c.order_id == order_id)
        .order_by(order_items.c.id)
    )
    items = items_result.mappings().all()
    return {"ok": True, "data": jsonable_encoder({**order, "items": items})}


@router.post("/create")
async def create_order_endpoint(
    payload: OrderCreateRequest,
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    # Enforce user_id from token
    user_id = int(current_user["id"])

    # Fetch address
    addr_res = await conn.execute(
        select(addresses).where(addresses.c.id == payload.address_id)
    )
    address_row = addr_res.mappings().first()
    if not address_row:
        raise HTTPException(status_code=404, detail="Address not found")
    if int(address_row["user_id"]) != user_id:
        raise HTTPException(status_code=403, detail="Address not owned by user")
    
    address_dict = dict(address_row)

    # Inventory Check (Pre-order)
    for item in payload.items:
        prod = (
            await conn.execute(select(products.c.stock).where(products.c.id == item.product_id))
        ).mappings().first()
        if not prod:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if prod["stock"] < item.quantity:
            raise HTTPException(status_code=409, detail=f"Product {item.product_id} is out of stock")

    try:
        slot = await reserve_slot(conn, payload.appointment_slot_id)
    except ValueError as err:
        if str(err) == "slot_full":
            raise HTTPException(status_code=409, detail="Slot full")
        raise HTTPException(status_code=404, detail="Slot not found")

    try:
        order = await create_order(
            conn=conn,
            user_id=user_id,
            appointment_slot=slot,
            address=address_dict,
            items=[item.model_dump() for item in payload.items],
            cold_chain_type=payload.cold_chain_type,
            payment_method=payload.payment_method,
            delivery_fee=15.0,
            notes=payload.notes,
            coupon_issue_id=payload.coupon_issue_id,
        )
    except ValueError as err:
        code = str(err)
        mapping = {
            "coupon_not_found": "优惠券不存在",
            "coupon_not_owned": "优惠券不属于当前用户",
            "coupon_used": "优惠券已使用",
            "coupon_expired": "优惠券已过期",
            "coupon_inactive": "优惠券未启用",
            "coupon_not_started": "优惠券未开始",
            "coupon_min_spend": "未满足使用门槛",
        }
        if code in mapping:
            raise HTTPException(status_code=409, detail=mapping[code])
        raise

    await order_hub.broadcast(
        str(order["id"]),
        {"type": "order_created", "order_id": order["id"], "status": order["status"]},
    )
    await order_hub.broadcast(
        "orders", {"type": "order_event", "summary": f"Order {order['order_no']} created"}
    )
    return {"ok": True, "data": jsonable_encoder(order)}


@router.get("/{order_id}")
async def get_order(order_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    order = await load_order(conn, order_id)
    items_result = await conn.execute(
        select(order_items)
        .where(order_items.c.order_id == order_id)
        .order_by(order_items.c.id)
    )
    items = items_result.mappings().all()
    return {"ok": True, "data": jsonable_encoder({**order, "items": items})}


class DispatchRequest(BaseModel):
    delivery_point_id: int | None = None


class OrderAddressUpdate(BaseModel):
    ship_name: str | None = None
    ship_phone: str | None = None
    ship_city: str | None = None
    ship_district: str | None = None
    ship_detail: str | None = None
    ship_lat: float | None = None
    ship_lng: float | None = None
    priority: str | None = None
    reason: str | None = None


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


@router.post("/{order_id}/dispatch")
async def dispatch_order(
    order_id: int,
    payload: DispatchRequest | None = None,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["order:dispatch"])),
) -> dict:
    result = await dispatch_order_service(
        conn,
        order_id=order_id,
        delivery_point_id=payload.delivery_point_id if payload else None,
        source="manual",
    )
    return {"ok": True, "data": jsonable_encoder(result)}


@router.post("/{order_id}/status")
async def update_status(
    order_id: int,
    payload: OrderStatusUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["order:status"])),
) -> dict:
    order = await load_order(conn, order_id)
    previous_status = str(order["status"])
    next_status = str(payload.status)

    items_result = await conn.execute(
        select(order_items.c.product_id, order_items.c.quantity).where(order_items.c.order_id == order_id)
    )
    items = [dict(r) for r in items_result.mappings().all()]

    origin_delivery_point_id = order.get("origin_delivery_point_id")
    if (
        next_status == "delivered"
        and previous_status != "delivered"
        and origin_delivery_point_id is not None
        and items
    ):
        try:
            await confirm_out_for_order(
                conn,
                delivery_point_id=int(origin_delivery_point_id),
                order_id=order_id,
                items=items,
            )
        except ValueError as e:
            if str(e) in {"insufficient_inventory", "reserved_exceeds_on_hand"}:
                raise HTTPException(status_code=409, detail=str(e))
            raise

                                                                       
        for it in items:
            line_total = float(it["quantity"]) * float(
                (await conn.execute(select(products.c.price).where(products.c.id == int(it["product_id"]))))
                .scalar()
                or 0
            )
            await conn.execute(
                update(products)
                .where(products.c.id == int(it["product_id"]))
                .values(
                    sales=products.c.sales + int(it["quantity"]),
                    sales_amount=products.c.sales_amount + line_total,
                )
            )

    if (
        next_status == "cancelled"
        and previous_status != "cancelled"
        and origin_delivery_point_id is not None
        and items
    ):
        try:
            await release_for_order(
                conn,
                delivery_point_id=int(origin_delivery_point_id),
                order_id=order_id,
                items=items,
            )
        except ValueError as e:
            if str(e) in {"insufficient_inventory", "reserved_exceeds_on_hand"}:
                raise HTTPException(status_code=409, detail=str(e))
            raise

    await conn.execute(update(orders).where(orders.c.id == order_id).values(status=next_status))

    if next_status in {"delivered", "cancelled"} and order.get("drone_id"):
        await update_drone_status(conn, int(order["drone_id"]), "idle")

    order = await load_order(conn, order_id)
    await order_hub.broadcast(str(order_id), {"type": "status_update", "order_id": order_id, "status": order["status"]})
    await order_hub.broadcast(
        "orders",
        {"type": "order_event", "summary": f"Order {order['order_no']} status: {order['status']}"},
    )
    return {"ok": True, "data": jsonable_encoder(order)}


@router.post("/{order_id}/proof")
async def confirm_delivery_with_proof(
    order_id: int,
    payload: OrderDeliveryProof,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    # Logic similar to _complete_delivery in simulation_service.py
    # This endpoint is called by the drone or its agent.
    order = await load_order(conn, order_id)
    if order["status"] == "delivered":
        return {"ok": True, "data": jsonable_encoder(order)}

    now = datetime.utcnow()
    items_result = await conn.execute(
        select(order_items.c.product_id, order_items.c.quantity).where(order_items.c.order_id == order_id)
    )
    items = [dict(r) for r in items_result.mappings().all()]

    origin_delivery_point_id = order.get("origin_delivery_point_id")
    if origin_delivery_point_id is not None and items:
        try:
            await confirm_out_for_order(
                conn,
                delivery_point_id=int(origin_delivery_point_id),
                order_id=order_id,
                items=items,
            )
        except Exception:
            pass

        for it in items:
            line_total = float(it["quantity"]) * float(
                (await conn.execute(select(products.c.price).where(products.c.id == int(it["product_id"]))))
                .scalar()
                or 0
            )
            await conn.execute(
                update(products)
                .where(products.c.id == int(it["product_id"]))
                .values(
                    sales=products.c.sales + int(it["quantity"]),
                    sales_amount=products.c.sales_amount + line_total,
                )
            )

    await conn.execute(
        update(orders)
        .where(orders.c.id == order_id)
        .values(
            status="delivered",
            proof_photo_url=payload.photo_url,
            eta_at=now,
            updated_at=now
        )
    )

    if order.get("drone_id"):
        await conn.execute(
            update(drones)
            .where(drones.c.id == int(order["drone_id"]))
            .values(status="idle", last_seen_at=now)
        )

    await conn.execute(
        update(routes)
        .where(routes.c.order_id == order_id)
        .values(status="completed", updated_at=now)
    )

    order = await load_order(conn, order_id)
    await order_hub.broadcast(
        str(order_id),
        {"type": "status_update", "order_id": order_id, "status": "delivered", "proof_photo_url": payload.photo_url},
    )
    await order_hub.broadcast(
        "orders",
        {"type": "order_event", "summary": f"Order {order['order_no']} delivered with proof photo"},
    )
    return {"ok": True, "data": jsonable_encoder(order)}


@router.post("/{order_id}/confirm")
async def confirm_order(
    order_id: int,
    current_user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    order = await load_order(conn, order_id)
    if int(order["user_id"]) != int(current_user["id"]):
        raise HTTPException(status_code=404, detail="Order not found")
    if order["status"] != "delivered":
        raise HTTPException(status_code=409, detail="Order not delivered")
    if order.get("confirmed_at") is None:
        await conn.execute(
            update(orders)
            .where(orders.c.id == order_id)
            .values(confirmed_at=datetime.utcnow(), updated_at=datetime.utcnow())
        )
        points = int(round(float(order["total_price"]) * 10))
        exists = (
            await conn.execute(
                select(membership_ledger.c.id).where(membership_ledger.c.order_id == order_id)
            )
        ).first()
        if not exists:
            await conn.execute(
                insert(membership_ledger).values(
                    user_id=int(order["user_id"]),
                    order_id=order_id,
                    points_change=points,
                    spend_amount=float(order["total_price"]),
                    created_at=datetime.utcnow(),
                )
            )
        await refresh_membership(conn, int(order["user_id"]))

    order = await load_order(conn, order_id)
    return {"ok": True, "data": jsonable_encoder(order)}


@router.get("/{order_id}/tracking")
async def get_tracking(order_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    order = await load_order(conn, order_id)
    now = datetime.utcnow()

    telemetry_result = await conn.execute(
        select(drone_telemetry)
        .where(drone_telemetry.c.order_id == order_id)
        .order_by(desc(drone_telemetry.c.recorded_at))
        .limit(1)
    )
    telemetry = telemetry_result.mappings().first()

    route_result = await conn.execute(select(routes).where(routes.c.order_id == order_id).limit(1))
    route = route_result.mappings().first()
    pts: list[dict] = []
    if route:
        pts_result = await conn.execute(
            select(route_points.c.seq, route_points.c.lat, route_points.c.lng)
            .where(route_points.c.route_id == route["id"])
            .order_by(route_points.c.seq)
        )
        pts = pts_result.mappings().all()

    alerts_result = await conn.execute(
        select(cold_chain_alerts.c.id, cold_chain_alerts.c.message, cold_chain_alerts.c.temperature_c, cold_chain_alerts.c.min_temp, cold_chain_alerts.c.max_temp, cold_chain_alerts.c.created_at, cold_chain_alerts.c.resolved_at)
        .where(cold_chain_alerts.c.order_id == order_id)
        .order_by(desc(cold_chain_alerts.c.created_at))
        .limit(20)
    )
    alerts = []
    for a in alerts_result.mappings().all():
        alerts.append(
            {
                "id": a["id"],
                "message": a["message"],
                "temperature_c": a["temperature_c"],
                "min_temp": a["min_temp"],
                "max_temp": a["max_temp"],
                "created_at": a["created_at"],
                "acknowledged": a.get("resolved_at") is not None,
            }
        )

    eta_minutes = None
    if order["status"] in {"dispatched", "in_transit"}:
        if order.get("eta_at"):
            remaining_sec = int((order["eta_at"] - now).total_seconds())
            eta_minutes = max(0, int(remaining_sec / 60))
        elif route:
            eta_minutes = int(route.get("eta_minutes") or 0)

    origin = None
    if order.get("origin_delivery_point_id"):
        origin_result = await conn.execute(
            select(delivery_points.c.lat, delivery_points.c.lng)
            .where(delivery_points.c.id == order["origin_delivery_point_id"])
            .limit(1)
        )
        origin_row = origin_result.mappings().first()
        if origin_row:
            origin = {"lat": origin_row["lat"], "lng": origin_row["lng"]}

    data = {
        "order_id": order_id,
        "status": order["status"],
        "eta_minutes": eta_minutes,
        "eta_at": order.get("eta_at"),
        "temperature_c": telemetry["temperature_c"] if telemetry else None,
        "humidity_pct": telemetry["humidity_pct"] if telemetry else None,
        "drone": {
            "drone_id": telemetry["drone_id"],
            "lat": telemetry["lat"],
            "lng": telemetry["lng"],
            "altitude_m": telemetry["altitude_m"],
            "speed_mps": telemetry["speed_mps"],
            "battery_pct": telemetry["battery_pct"],
        }
        if telemetry
        else None,
        "route": pts,
        "origin": origin,
        "destination": {"lat": order["ship_lat"], "lng": order["ship_lng"]},
        "alerts": alerts,
        "last_update": telemetry["recorded_at"] if telemetry else order["updated_at"],
    }
    return {"ok": True, "data": jsonable_encoder(data)}


@router.post("/{order_id}/tracking")
async def update_tracking(order_id: int, payload: TrackingUpdateRequest, conn: AsyncConnection = Depends(get_db)) -> dict:
    order = await load_order(conn, order_id)
    if not order.get("drone_id"):
        raise HTTPException(status_code=409, detail="Order not assigned")

    if order["status"] == "dispatched":
        await conn.execute(update(orders).where(orders.c.id == order_id).values(status="in_transit"))
        order = await load_order(conn, order_id)

    telemetry_payload = {
        "drone_id": int(order["drone_id"]),
        "order_id": order_id,
        "lat": payload.lat,
        "lng": payload.lng,
        "altitude_m": payload.altitude_m,
        "speed_mps": payload.speed_mps,
        "battery_pct": payload.battery_pct,
        "temperature_c": payload.temperature_c,
        "humidity_pct": payload.humidity_pct,
        "recorded_at": datetime.utcnow(),
    }
    result = await conn.execute(insert(drone_telemetry).values(**telemetry_payload))
    telemetry_payload["id"] = result.lastrowid

    await conn.execute(
        update(drones)
        .where(drones.c.id == int(order["drone_id"]))
        .values(
            lat=payload.lat,
            lng=payload.lng,
            altitude_m=payload.altitude_m,
            speed_mps=payload.speed_mps,
            battery_pct=payload.battery_pct,
            last_seen_at=telemetry_payload["recorded_at"],
        )
    )

    alert = await check_temperature(conn, order_id, order["cold_chain_type"], payload.temperature_c)
    await order_hub.broadcast(
        str(order_id),
        {
            "type": "tracking_update",
            "order_id": order_id,
            "telemetry": jsonable_encoder(telemetry_payload),
            "alert": jsonable_encoder(alert) if alert else None,
        },
    )
    return {"ok": True, "data": jsonable_encoder(telemetry_payload)}


@router.post("/{order_id}/address")
async def update_order_address(
    order_id: int,
    payload: OrderAddressUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["order:address"])),
) -> dict:
    order = await load_order(conn, order_id)
    updates = {}
    for field in ["ship_name", "ship_phone", "ship_city", "ship_district", "ship_detail", "ship_lat", "ship_lng"]:
        value = getattr(payload, field)
        if value is not None:
            updates[field] = value
    if not updates:
        raise HTTPException(status_code=400, detail="No address changes")

    updates["updated_at"] = datetime.utcnow()
    await conn.execute(update(orders).where(orders.c.id == order_id).values(**updates))
    order = await load_order(conn, order_id)

    if order.get("drone_id") and order["status"] in {"dispatched", "in_transit"}:
        telemetry_result = await conn.execute(
            select(drone_telemetry)
            .where(drone_telemetry.c.drone_id == order["drone_id"])
            .order_by(desc(drone_telemetry.c.recorded_at))
            .limit(1)
        )
        telemetry = telemetry_result.mappings().first()

        start_lat = telemetry["lat"] if telemetry else order["ship_lat"]
        start_lng = telemetry["lng"] if telemetry else order["ship_lng"]
        if order.get("origin_delivery_point_id") and not telemetry:
            point_result = await conn.execute(
                select(delivery_points.c.lat, delivery_points.c.lng).where(
                    delivery_points.c.id == order["origin_delivery_point_id"]
                )
            )
            point = point_result.mappings().first()
            if point:
                start_lat = point["lat"]
                start_lng = point["lng"]

        route = await upsert_route(
            conn,
            order_id=order_id,
            drone_id=int(order["drone_id"]),
            start_lat=float(start_lat),
            start_lng=float(start_lng),
            dest_lat=float(order["ship_lat"]),
            dest_lng=float(order["ship_lng"]),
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
        await order_hub.broadcast(
            "orders",
            {"type": "order_event", "summary": f"Order {order['order_no']} address updated, route replanned"},
        )

    return {"ok": True, "data": jsonable_encoder(order)}


@router.post("/{order_id}/feedback")
async def submit_feedback(order_id: int, payload: FeedbackCreate, conn: AsyncConnection = Depends(get_db)) -> dict:
    order = await load_order(conn, order_id)
    if order["status"] != "delivered" or order.get("confirmed_at") is None:
        raise HTTPException(status_code=409, detail="Order not confirmed")

    import json

    fb_payload = {
        "order_id": order_id,
        "user_id": order["user_id"],
        "rating": payload.rating,
        "comment": payload.comment,
        "photos_json": json.dumps(payload.photos or []),
        "is_public": True,
    }
    res = await conn.execute(insert(feedback).values(**fb_payload))
    fb_id = res.lastrowid
    result = await conn.execute(select(feedback).where(feedback.c.id == fb_id))
    fb = result.mappings().first()

                                                                        
    product_ids_result = await conn.execute(
        select(order_items.c.product_id).where(order_items.c.order_id == order_id).distinct()
    )
    product_ids = [int(r[0]) for r in product_ids_result.all()]
    if product_ids:
        avg_result = await conn.execute(
            select(
                order_items.c.product_id.label("product_id"),
                func.avg(feedback.c.rating).label("avg_rating"),
            )
            .select_from(feedback.join(order_items, feedback.c.order_id == order_items.c.order_id))
            .where(order_items.c.product_id.in_(product_ids))
            .group_by(order_items.c.product_id)
        )
        for row in avg_result.mappings().all():
            await conn.execute(
                update(products)
                .where(products.c.id == int(row["product_id"]))
                .values(rating=float(row["avg_rating"] or 0))
            )

    return {"ok": True, "data": jsonable_encoder(fb)}


@router.post("/{order_id}/pay")
async def pay_order(
    order_id: int,
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    order = await load_order(conn, order_id)
    if int(order["user_id"]) != int(current_user["id"]):
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order["status"] != "created":
        raise HTTPException(status_code=409, detail="Order cannot be paid")
        
    # Mock Payment Success
    now = datetime.utcnow()
    await conn.execute(
        update(orders)
        .where(orders.c.id == order_id)
        .values(status="paid", updated_at=now)
    )
    
    # Record payment
    await conn.execute(
        insert(payments).values(
            order_id=order_id,
            amount=order["total_price"],
            status="paid",
            method=order["payment_method"],
            idempotency_key=f"tx_{order_id}_{int(now.timestamp())}",
            created_at=now,
            updated_at=now
        )
    )

    await order_hub.broadcast(
        str(order_id),
        {"type": "status_update", "order_id": order_id, "status": "paid"},
    )
    
    return {"ok": True, "data": {"status": "paid"}}
