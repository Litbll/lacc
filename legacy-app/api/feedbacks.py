from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.db.session import get_db
from app.db.tables import feedback, order_items, products, users

router = APIRouter(prefix="/feedback", tags=["评价"])
router_admin = APIRouter(prefix="/admin/feedback", tags=["评价管理"])


@router.get("/public")
async def list_public_feedback(
    product_id: int | None = None,
    limit: int = 20,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(
            feedback.c.id,
            feedback.c.order_id,
            feedback.c.user_id,
            feedback.c.rating,
            feedback.c.comment,
            feedback.c.photos_json,
            feedback.c.created_at,
            users.c.name.label("user_name"),
        )
        .select_from(feedback.join(users, users.c.id == feedback.c.user_id))
        .where(feedback.c.is_public.is_(True))
        .order_by(desc(feedback.c.created_at))
    )
    if product_id is not None:
        query = query.select_from(
            feedback.join(order_items, order_items.c.order_id == feedback.c.order_id)
            .join(users, users.c.id == feedback.c.user_id)
        ).where(order_items.c.product_id == product_id)

    rows = (await conn.execute(query.offset(offset).limit(limit))).mappings().all()
    data = []
    for r in rows:
        photos = []
        if r.get("photos_json"):
            try:
                photos = json.loads(r["photos_json"])
            except Exception:
                photos = []
        data.append({**dict(r), "photos": photos})
    return {"ok": True, "data": jsonable_encoder(data)}


@router_admin.get("")
async def list_feedback_admin(
    product_id: int | None = None,
    user_id: int | None = None,
    rating: int | None = None,
    is_public: bool | None = None,
    limit: int = 50,
    offset: int = 0,
    _ctx=Depends(require_permissions(["feedback:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(
            feedback.c.id,
            feedback.c.order_id,
            feedback.c.user_id,
            feedback.c.rating,
            feedback.c.comment,
            feedback.c.photos_json,
            feedback.c.created_at,
            feedback.c.is_public,
            users.c.name.label("user_name"),
            order_items.c.product_id,
            products.c.name.label("product_name"),
        )
        .select_from(
            feedback.join(users, users.c.id == feedback.c.user_id)
            .join(order_items, order_items.c.order_id == feedback.c.order_id)
            .join(products, products.c.id == order_items.c.product_id)
        )
        .order_by(desc(feedback.c.created_at))
    )

    if product_id is not None:
        query = query.where(order_items.c.product_id == product_id)
    if user_id is not None:
        query = query.where(feedback.c.user_id == user_id)
    if rating is not None:
        query = query.where(feedback.c.rating >= rating)
    if is_public is not None:
        query = query.where(feedback.c.is_public == is_public)

    rows = (await conn.execute(query.offset(offset).limit(limit))).mappings().all()
    grouped: dict[int, dict] = {}
    for row in rows:
        fb_id = int(row["id"])
        item = grouped.get(fb_id)
        if not item:
            photos = []
            if row.get("photos_json"):
                try:
                    photos = json.loads(row["photos_json"])
                except Exception:
                    photos = []
            item = {
                "id": fb_id,
                "order_id": row["order_id"],
                "user_id": row["user_id"],
                "user_name": row["user_name"],
                "rating": row["rating"],
                "comment": row["comment"],
                "photos": photos,
                "created_at": row["created_at"],
                "is_public": row["is_public"],
                "products": [],
            }
            grouped[fb_id] = item
        item["products"].append({"id": row["product_id"], "name": row["product_name"]})

    return {"ok": True, "data": jsonable_encoder(list(grouped.values()))}
