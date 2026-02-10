from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import product_categories, products

router = APIRouter(prefix="/product-categories", tags=["分类管理"])


class ProductCategoryCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=64)
    description: str | None = Field(None, max_length=255)
    is_active: bool = True
    sort_order: int = 0


class ProductCategoryUpdate(BaseModel):
    code: str | None = Field(None, min_length=1, max_length=64)
    name: str | None = Field(None, min_length=1, max_length=64)
    description: str | None = Field(None, max_length=255)
    is_active: bool | None = None
    sort_order: int | None = None


@router.get("/list")
async def list_categories(
    active_only: bool = True,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = select(product_categories)
    if active_only:
        query = query.where(product_categories.c.is_active.is_(True))
    query = query.order_by(product_categories.c.sort_order, product_categories.c.id)
    result = await conn.execute(query)
    return {"ok": True, "data": jsonable_encoder(result.mappings().all())}


@router.post("/create")
async def create_category(
    payload: ProductCategoryCreate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product-category:manage"])),
) -> dict:
    code_exists = await conn.execute(select(product_categories.c.id).where(product_categories.c.code == payload.code))
    if code_exists.first():
        raise HTTPException(status_code=409, detail="分类编码已存在")
    name_exists = await conn.execute(select(product_categories.c.id).where(product_categories.c.name == payload.name))
    if name_exists.first():
        raise HTTPException(status_code=409, detail="分类名称已存在")

    now = datetime.utcnow()
    res = await conn.execute(
        insert(product_categories).values(
            code=payload.code,
            name=payload.name,
            description=payload.description,
            is_active=payload.is_active,
            sort_order=payload.sort_order,
            created_at=now,
            updated_at=now,
        )
    )
    category_id = res.lastrowid
    result = await conn.execute(select(product_categories).where(product_categories.c.id == category_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}


@router.patch("/{category_id}")
async def update_category(
    category_id: int,
    payload: ProductCategoryUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product-category:manage"])),
) -> dict:
    result = await conn.execute(select(product_categories).where(product_categories.c.id == category_id))
    existing = result.mappings().first()
    if not existing:
        raise HTTPException(status_code=404, detail="分类不存在")

    values = payload.model_dump(exclude_none=True)
    if "code" in values and values["code"] != existing["code"]:
        code_exists = await conn.execute(
            select(product_categories.c.id).where(product_categories.c.code == values["code"])
        )
        if code_exists.first():
            raise HTTPException(status_code=409, detail="分类编码已存在")
    if "name" in values and values["name"] != existing["name"]:
        name_exists = await conn.execute(
            select(product_categories.c.id).where(product_categories.c.name == values["name"])
        )
        if name_exists.first():
            raise HTTPException(status_code=409, detail="分类名称已存在")

    if values:
        values["updated_at"] = datetime.utcnow()
        await conn.execute(update(product_categories).where(product_categories.c.id == category_id).values(**values))

    if "code" in values and values["code"] != existing["code"]:
        await conn.execute(
            update(products)
            .where(products.c.category == existing["code"])
            .values(category=values["code"], updated_at=datetime.utcnow())
        )

    result = await conn.execute(select(product_categories).where(product_categories.c.id == category_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}


@router.delete("/{category_id}")
async def delete_category(
    category_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product-category:manage"])),
) -> dict:
    result = await conn.execute(select(product_categories).where(product_categories.c.id == category_id))
    existing = result.mappings().first()
    if not existing:
        raise HTTPException(status_code=404, detail="分类不存在")

    in_use = int(
        (
            await conn.execute(
                select(func.count(products.c.id)).where(products.c.category == existing["code"])
            )
        ).scalar()
        or 0
    )
    if in_use > 0:
        raise HTTPException(status_code=409, detail="分类已被商品使用，无法删除")

    await conn.execute(delete(product_categories).where(product_categories.c.id == category_id))
    return {"ok": True, "data": {"deleted": True}}
