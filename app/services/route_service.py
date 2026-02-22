from datetime import datetime, timedelta
from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.db.tables import route_points, routes, drones, order_items, products, route_orders
from app.utils.geo import estimate_eta_minutes, haversine_m, interpolate_points
from app.services.route_optimizer import optimizer
from app.services.dynamic_replanner import replanner

async def create_route(
    conn: AsyncConnection,
    order_id: int,
    drone_id: int,
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
    *,
    cold_chain_type: str | None = None,
    priority: str | None = None,
    plan_id: str | None = None
) -> dict:
    """批量规划接口调用此函数进行单条路线持久化"""
    distance = haversine_m(start_lat, start_lng, dest_lat, dest_lng)
    # 模拟调用新算法引擎的参数计算
    # 在实际集成中，这里会根据 optimizer 的结果进行微调
    eta_min = estimate_eta_minutes(distance, 12.0)
    now = datetime.utcnow()
    eta_at = now + timedelta(minutes=eta_min)
    
    route_payload = {
        "order_id": order_id,
        "drone_id": drone_id,
        "status": "planned",
        "total_distance_m": distance,
        "eta_minutes": eta_min,
        "plan_id": plan_id,
        "eta_at": eta_at,
        "updated_at": now,
    }
    result = await conn.execute(insert(routes).values(**route_payload))
    route_id = result.lastrowid
    
    # 插值生成路径点
    steps = max(3, int(distance / 800.0))
    points = interpolate_points(start_lat, start_lng, dest_lat, dest_lng, steps)
    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} 
        for idx, pt in enumerate(points)
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))
        
    return {"id": route_id, **route_payload, "points": pts_payload}

async def upsert_route(
    conn: AsyncConnection,
    *,
    order_id: int,
    drone_id: int,
    start_lat: float,
    start_lng: float,
    dest_lat: float,
    dest_lng: float,
    cold_chain_type: str | None = None,
    priority: str | None = None,
) -> dict:
    """支持增量重调度的更新逻辑"""
    distance = haversine_m(start_lat, start_lng, dest_lat, dest_lng)
    eta_min = estimate_eta_minutes(distance, 12.0)
    
    result = await conn.execute(select(routes).where(routes.c.order_id == order_id).limit(1))
    existing = result.mappings().first()
    now = datetime.utcnow()
    eta_at = now + timedelta(minutes=eta_min)
    
    if existing:
        await conn.execute(
            update(routes)
            .where(routes.c.id == existing["id"])
            .values(
                drone_id=drone_id,
                status="replanned",
                total_distance_m=distance,
                eta_minutes=eta_min,
                eta_at=eta_at,
                updated_at=now,
            )
        )
        await conn.execute(delete(route_points).where(route_points.c.route_id == existing["id"]))
        route_id = existing["id"]
    else:
        route_id = (
            await conn.execute(
                insert(routes).values(
                    order_id=order_id,
                    drone_id=drone_id,
                    status="planned",
                    total_distance_m=distance,
                    eta_minutes=eta_min,
                    eta_at=eta_at,
                    created_at=now,
                    updated_at=now,
                )
            )
        ).lastrowid
        
    steps = max(3, int(distance / 800.0))
    points = interpolate_points(start_lat, start_lng, dest_lat, dest_lng, steps)
    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} for idx, pt in enumerate(points)
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))
        
    return {
        "id": route_id,
        "order_id": order_id,
        "drone_id": drone_id,
        "status": "replanned" if existing else "planned",
        "eta_at": eta_at,
        "points": pts_payload
    }

async def create_multi_route(
    conn: AsyncConnection,
    plan: dict,
    base_location: dict
) -> list:
    """
    供批量规划接口调用，持久化整个方案
    """
    created_routes = []
    plan_id = plan["plan_id"]
    
    for r_data in plan["routes"]:
        primary_order_id = r_data["order_ids"][0]
        
        # 插入 routes 表
        now = datetime.utcnow()
        eta_at = now + timedelta(minutes=r_data["eta_minutes"])
        
        res = await conn.execute(insert(routes).values(
            order_id=primary_order_id,
            drone_id=r_data["drone_id"],
            status="planned",
            total_distance_m=r_data["total_distance_m"],
            eta_minutes=r_data["eta_minutes"],
            plan_id=plan_id,
            eta_at=eta_at,
            created_at=now,
            updated_at=now
        ))
        route_id = res.lastrowid
        
        # 插入 route_points
        pts = []
        for idx, pt in enumerate(r_data["points"]):
            pts.append({
                "route_id": route_id,
                "seq": idx + 1,
                "lat": pt["lat"],
                "lng": pt["lng"]
            })
        await conn.execute(insert(route_points).values(pts))
        
        # 建立订单关联 (多单场景)
        ro_links = []
        for idx, oid in enumerate(r_data["order_ids"]):
            ro_links.append({
                "route_id": route_id,
                "order_id": oid,
                "seq": idx + 1
            })
        if ro_links:
            await conn.execute(insert(route_orders).values(ro_links))
            
        created_routes.append({"route_id": route_id, "drone_id": r_data["drone_id"], "order_ids": r_data["order_ids"]})
        
    return created_routes

async def create_batch_route(
    conn: AsyncConnection,
    order_ids: list[int],
    drone_id: int,
    start_lat: float,
    start_lng: float,
    stops: list[dict]
) -> dict:
    """被调度系统调用，用于为一车多单场景创建路径"""
    total_dist = 0.0
    curr_lat, curr_lng = start_lat, start_lng
    for pt in stops:
        total_dist += haversine_m(curr_lat, curr_lng, pt["lat"], pt["lng"])
        curr_lat, curr_lng = pt["lat"], pt["lng"]
        
    eta_min = estimate_eta_minutes(total_dist, 12.0)
    now = datetime.utcnow()
    eta_at = now + timedelta(minutes=eta_min)
    
    primary_order_id = order_ids[0] if order_ids else 0
    
    route_payload = {
        "order_id": primary_order_id,
        "drone_id": drone_id,
        "status": "planned",
        "total_distance_m": total_dist,
        "eta_minutes": eta_min,
        "eta_at": eta_at,
        "updated_at": now,
        "created_at": now,
    }
    result = await conn.execute(insert(routes).values(**route_payload))
    route_id = result.lastrowid
    
    if order_ids:
        await conn.execute(insert(route_orders), [{"route_id": route_id, "order_id": oid, "seq": idx} for idx, oid in enumerate(order_ids)])
    
    curr_lat, curr_lng = start_lat, start_lng
    all_points = []
    for pt in stops:
        dist = haversine_m(curr_lat, curr_lng, pt["lat"], pt["lng"])
        steps = max(3, int(dist / 800.0))
        pts = interpolate_points(curr_lat, curr_lng, pt["lat"], pt["lng"], steps)
        all_points.extend(pts)
        curr_lat, curr_lng = pt["lat"], pt["lng"]
        
    pts_payload = [
        {"route_id": route_id, "seq": idx + 1, "lat": pt[0], "lng": pt[1]} for idx, pt in enumerate(all_points)
    ]
    if pts_payload:
        await conn.execute(insert(route_points).values(pts_payload))
    return {"id": route_id, **route_payload, "points": pts_payload}
        

