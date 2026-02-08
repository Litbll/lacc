from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import get_db
from app.db.tables import route_points, routes

router = APIRouter(prefix="/routes")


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
