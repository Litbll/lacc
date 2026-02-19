from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import case, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import (
    cold_chain_alerts,
    delivery_points,
    drone_telemetry,
    drones,
    order_items,
    orders,
    payments,
    products,
)

router = APIRouter(prefix="/admin", tags=["admin"])


def _pct_change(current: float, previous: float) -> float:
    if previous <= 0:
        return 0.0 if current <= 0 else 100.0
    return round(((current - previous) / previous) * 100.0, 2)


def _trend(current: float, previous: float, compare_label: str) -> dict:
    pct = _pct_change(current, previous)
    direction = "flat"
    if pct > 0:
        direction = "up"
    elif pct < 0:
        direction = "down"
    return {"pct": pct, "direction": direction, "label": compare_label}


@router.get("/metrics")
async def metrics(
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["dashboard:read"])),
) -> dict:
    now = datetime.utcnow()

                      
    drones_total = int((await conn.execute(select(func.count(drones.c.id)))).scalar() or 0)
    drones_in_flight = int(
        (await conn.execute(select(func.count(drones.c.id)).where(drones.c.status == "in_flight"))).scalar() or 0
    )

    orders_total = int((await conn.execute(select(func.count(orders.c.id)))).scalar() or 0)
    result = await conn.execute(select(orders.c.status, func.count(orders.c.id)).group_by(orders.c.status))
    orders_by_status = {str(status): int(count) for status, count in result.all()}

    alerts_unack = int(
        (
            await conn.execute(
                select(func.count(cold_chain_alerts.c.id)).where(cold_chain_alerts.c.resolved_at.is_(None))
            )
        ).scalar()
        or 0
    )

    sales_total = float(
        (
            await conn.execute(select(func.sum(payments.c.amount)).where(payments.c.status == "paid"))
        ).scalar()
        or 0.0
    )

                   
    last_24h_start = now - timedelta(hours=24)
    prev_24h_start = now - timedelta(hours=48)
    last_7d_start = now - timedelta(days=7)
    prev_7d_start = now - timedelta(days=14)

    orders_24h = int(
        (
            await conn.execute(select(func.count(orders.c.id)).where(orders.c.created_at >= last_24h_start))
        ).scalar()
        or 0
    )
    orders_prev_24h = int(
        (
            await conn.execute(
                select(func.count(orders.c.id)).where(
                    orders.c.created_at >= prev_24h_start, orders.c.created_at < last_24h_start
                )
            )
        ).scalar()
        or 0
    )

    drones_new_7d = int(
        (
            await conn.execute(select(func.count(drones.c.id)).where(drones.c.created_at >= last_7d_start))
        ).scalar()
        or 0
    )
    drones_prev_7d = int(
        (
            await conn.execute(
                select(func.count(drones.c.id)).where(
                    drones.c.created_at >= prev_7d_start, drones.c.created_at < last_7d_start
                )
            )
        ).scalar()
        or 0
    )

    alerts_24h = int(
        (
            await conn.execute(
                select(func.count(cold_chain_alerts.c.id)).where(cold_chain_alerts.c.created_at >= last_24h_start)
            )
        ).scalar()
        or 0
    )
    alerts_prev_24h = int(
        (
            await conn.execute(
                select(func.count(cold_chain_alerts.c.id)).where(
                    cold_chain_alerts.c.created_at >= prev_24h_start,
                    cold_chain_alerts.c.created_at < last_24h_start,
                )
            )
        ).scalar()
        or 0
    )

    sales_7d = float(
        (
            await conn.execute(
                select(func.sum(payments.c.amount)).where(
                    payments.c.status == "paid",
                    payments.c.updated_at >= last_7d_start,
                )
            )
        ).scalar()
        or 0.0
    )
    sales_prev_7d = float(
        (
            await conn.execute(
                select(func.sum(payments.c.amount)).where(
                    payments.c.status == "paid",
                    payments.c.updated_at >= prev_7d_start,
                    payments.c.updated_at < last_7d_start,
                )
            )
        ).scalar()
        or 0.0
    )

    delivered_7d = int(
        (
            await conn.execute(
                select(func.count(orders.c.id)).where(
                    orders.c.status == "delivered",
                    orders.c.updated_at >= last_7d_start,
                )
            )
        ).scalar()
        or 0
    )
    on_time_7d = int(
        (
            await conn.execute(
                select(func.count(orders.c.id)).where(
                    orders.c.status == "delivered",
                    orders.c.updated_at >= last_7d_start,
                    or_(orders.c.eta_at.is_(None), orders.c.updated_at <= orders.c.eta_at),
                )
            )
        ).scalar()
        or 0
    )
    on_time_rate = round((on_time_7d / delivered_7d) * 100.0, 2) if delivered_7d else 0.0

    delivered_prev_7d = int(
        (
            await conn.execute(
                select(func.count(orders.c.id)).where(
                    orders.c.status == "delivered",
                    orders.c.updated_at >= prev_7d_start,
                    orders.c.updated_at < last_7d_start,
                )
            )
        ).scalar()
        or 0
    )
    on_time_prev_7d = int(
        (
            await conn.execute(
                select(func.count(orders.c.id)).where(
                    orders.c.status == "delivered",
                    orders.c.updated_at >= prev_7d_start,
                    orders.c.updated_at < last_7d_start,
                    or_(orders.c.eta_at.is_(None), orders.c.updated_at <= orders.c.eta_at),
                )
            )
        ).scalar()
        or 0
    )
    on_time_rate_prev = round((on_time_prev_7d / delivered_prev_7d) * 100.0, 2) if delivered_prev_7d else 0.0

                                                                                        
    last_5m_start = now - timedelta(minutes=5)
    prev_5m_start = now - timedelta(minutes=10)
    active_flight_5m = int(
        (
            await conn.execute(
                select(func.count(func.distinct(drone_telemetry.c.drone_id))).where(
                    drone_telemetry.c.recorded_at >= last_5m_start,
                    drone_telemetry.c.order_id.is_not(None),
                )
            )
        ).scalar()
        or 0
    )
    active_flight_prev_5m = int(
        (
            await conn.execute(
                select(func.count(func.distinct(drone_telemetry.c.drone_id))).where(
                    drone_telemetry.c.recorded_at >= prev_5m_start,
                    drone_telemetry.c.recorded_at < last_5m_start,
                    drone_telemetry.c.order_id.is_not(None),
                )
            )
        ).scalar()
        or 0
    )

    trends = {
        "drones_total": _trend(drones_new_7d, drones_prev_7d, "较前 7 天"),
        "drones_in_flight": _trend(active_flight_5m, active_flight_prev_5m, "较前 5 分钟"),
        "orders_total": _trend(orders_24h, orders_prev_24h, "较前 24 小时"),
        "alerts_unacknowledged": _trend(alerts_24h, alerts_prev_24h, "较前 24 小时"),
        "sales_total": _trend(sales_7d, sales_prev_7d, "较前 7 天"),
        "on_time_rate": _trend(on_time_rate, on_time_rate_prev, "较前 7 天"),
    }

                                      
    hourly_result = await conn.execute(
        select(
            func.date_format(orders.c.created_at, "%m-%d %H:00").label("bucket"),
            func.count(orders.c.id).label("count"),
        )
        .where(orders.c.created_at >= last_24h_start)
        .group_by("bucket")
        .order_by("bucket")
    )
    orders_hourly = [{"ts": str(r["bucket"]), "count": int(r["count"])} for r in hourly_result.mappings().all()]

                                    
    daily_result = await conn.execute(
        select(
            func.date(orders.c.created_at).label("day"),
            func.count(orders.c.id).label("created"),
            func.sum(case((orders.c.status == "delivered", 1), else_=0)).label("delivered"),
            func.sum(case((orders.c.status == "cancelled", 1), else_=0)).label("cancelled"),
        )
        .where(orders.c.created_at >= last_7d_start)
        .group_by("day")
        .order_by("day")
    )
    orders_daily = [
        {
            "date": str(r["day"]),
            "created": int(r["created"] or 0),
            "delivered": int(r["delivered"] or 0),
            "cancelled": int(r["cancelled"] or 0),
        }
        for r in daily_result.mappings().all()
    ]

    alerts_daily_result = await conn.execute(
        select(
            func.date(cold_chain_alerts.c.created_at).label("day"),
            func.count(cold_chain_alerts.c.id).label("created"),
        )
        .where(cold_chain_alerts.c.created_at >= last_7d_start)
        .group_by("day")
        .order_by("day")
    )
    alerts_daily = [
        {"date": str(r["day"]), "created": int(r["created"] or 0)} for r in alerts_daily_result.mappings().all()
    ]

                                                                              
    last_60m_start = now - timedelta(minutes=60)
    telemetry_bucket_result = await conn.execute(
        select(
            func.date_format(drone_telemetry.c.recorded_at, "%H:%i").label("bucket"),
            func.avg(drone_telemetry.c.temperature_c).label("avg_temp"),
            func.avg(drone_telemetry.c.humidity_pct).label("avg_humidity"),
        )
        .where(drone_telemetry.c.recorded_at >= last_60m_start, drone_telemetry.c.order_id.is_not(None))
        .group_by("bucket")
        .order_by("bucket")
    )
    cold_chain_telemetry = [
        {
            "ts": str(r["bucket"]),
            "avg_temp": float(r["avg_temp"] or 0),
            "avg_humidity": float(r["avg_humidity"] or 0),
        }
        for r in telemetry_bucket_result.mappings().all()
    ]

               
    top_products_result = await conn.execute(
        select(products.c.id, products.c.name, products.c.sales, products.c.rating)
        .order_by(products.c.sales.desc())
        .limit(3)
    )
    top_products = [
        {"id": int(r["id"]), "name": str(r["name"]), "sales": int(r["sales"]), "rating": float(r["rating"])}
        for r in top_products_result.mappings().all()
    ]

                                                                                     
    top_points_result = await conn.execute(
        select(
            delivery_points.c.id,
            delivery_points.c.name,
            func.count(orders.c.id).label("orders_7d"),
        )
        .select_from(orders.join(delivery_points, orders.c.origin_delivery_point_id == delivery_points.c.id))
        .where(orders.c.created_at >= last_7d_start)
        .group_by(delivery_points.c.id, delivery_points.c.name)
        .order_by(func.count(orders.c.id).desc())
        .limit(3)
    )
    top_delivery_points = [
        {"id": int(r["id"]), "name": str(r["name"]), "orders_7d": int(r["orders_7d"] or 0)}
        for r in top_points_result.mappings().all()
    ]

                                                                                      
    # Updated to 24h for better density and "light & shadow" effect
    last_24h_start = now - timedelta(hours=24)
    heat_result = await conn.execute(
        select(orders.c.ship_lat, orders.c.ship_lng)
        .where(orders.c.created_at >= last_24h_start)
        .order_by(desc(orders.c.created_at))
        .limit(1000)
    )
    order_heat_points = [
        {"lat": float(r["ship_lat"]), "lng": float(r["ship_lng"])} for r in heat_result.mappings().all()
    ]

    data = {
        "drones_total": drones_total,
        "drones_in_flight": drones_in_flight,
        "orders_total": orders_total,
        "orders_by_status": orders_by_status,
        "alerts_unacknowledged": alerts_unack,
        "sales_total": sales_total,
        "on_time_rate": on_time_rate,
        "trends": trends,
        "series": {
            "orders_hourly": orders_hourly,
            "orders_daily": orders_daily,
            "alerts_daily": alerts_daily,
            "cold_chain_telemetry": cold_chain_telemetry,
        },
        "top": {
            "products": top_products,
            "delivery_points": top_delivery_points,
            "order_heat_points": order_heat_points,
        },
    }
    return {"ok": True, "data": jsonable_encoder(data)}
