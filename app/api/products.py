from typing import Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import delivery_point_inventory, product_categories, products
router = APIRouter(prefix="/products")
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    category: str = Field(..., min_length=1, max_length=64)
    price: float = Field(..., ge=0)
    stock: int = Field(0, ge=0)
    cold_chain_type: str = Field("normal", min_length=1, max_length=16)
    description: str = ""
    image_url: str | None = Field(None, max_length=255)
class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=128)
    category: str | None = Field(None, min_length=1, max_length=64)
    price: float | None = Field(None, ge=0)
    stock: int | None = Field(None, ge=0)
    cold_chain_type: str | None = Field(None, min_length=1, max_length=16)
    description: str | None = None
    image_url: str | None = Field(None, max_length=255)
class ProductsImport(BaseModel):
    items: list[ProductCreate] = Field(default_factory=list)
@router.get("/list")
async def list_products(
    category: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    limit: int = 50,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    stock_subquery = (
        select(
            delivery_point_inventory.c.product_id,
            func.sum(delivery_point_inventory.c.on_hand - delivery_point_inventory.c.reserved).label("real_stock")
        )
        .group_by(delivery_point_inventory.c.product_id)
        .subquery()
    )
    query = select(
        products.c.id,
        products.c.name,
        products.c.category,
        product_categories.c.name.label("category_name"),
        products.c.price,
        func.coalesce(stock_subquery.c.real_stock, 0).label("stock"),
        products.c.cold_chain_type,
        products.c.rating,
        products.c.sales,
        products.c.sales_amount,
        products.c.description,
        products.c.image_url,
        products.c.created_at,
        products.c.updated_at
    ).outerjoin(
        stock_subquery, products.c.id == stock_subquery.c.product_id
    ).outerjoin(
        product_categories, products.c.category == product_categories.c.code
    )
    if category:
        query = query.where(products.c.category == category)
    if search:
        query = query.where(products.c.name.ilike(f"%{search}%"))
    sort_column: Any = products.c.id
    if sort == "price":
        sort_column = products.c.price
    elif sort == "sales":
        sort_column = products.c.sales.desc()
    elif sort == "rating":
        sort_column = products.c.rating.desc()
    query = query.order_by(sort_column)
    result = await conn.execute(query.offset(offset).limit(limit))
    data = result.mappings().all()
    return {"ok": True, "data": jsonable_encoder(data)}
@router.get("")
async def list_products_alias(
    category: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    limit: int = 50,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    return await list_products(category, search, sort, limit, offset, conn)
@router.get("/categories")
async def list_product_categories(conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(
        select(product_categories)
        .where(product_categories.c.is_active.is_(True))
        .order_by(product_categories.c.sort_order, product_categories.c.id)
    )
    rows = [dict(r) for r in result.mappings().all()]
    if not rows:
        fallback = await conn.execute(
            select(products.c.category)
            .distinct()
            .order_by(products.c.category)
        )
        rows = [{"id": None, "code": str(r[0]), "name": str(r[0])} for r in fallback.all()]
    payload = [{"id": r.get("id"), "code": r.get("code"), "name": r.get("name")} for r in rows]
    return {"ok": True, "data": jsonable_encoder(payload)}
@router.get("/{product_id:int}")
async def get_product(product_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    stock_subquery = (
        select(
            delivery_point_inventory.c.product_id,
            func.sum(delivery_point_inventory.c.on_hand - delivery_point_inventory.c.reserved).label("real_stock")
        )
        .where(delivery_point_inventory.c.product_id == product_id)
        .group_by(delivery_point_inventory.c.product_id)
        .subquery()
    )
    query = select(
        products.c.id,
        products.c.name,
        products.c.category,
        product_categories.c.name.label("category_name"),
        products.c.price,
        func.coalesce(stock_subquery.c.real_stock, 0).label("stock"),
        products.c.cold_chain_type,
        products.c.rating,
        products.c.sales,
        products.c.sales_amount,
        products.c.description,
        products.c.image_url,
        products.c.created_at,
        products.c.updated_at
    ).outerjoin(
        stock_subquery, products.c.id == stock_subquery.c.product_id
    ).outerjoin(
        product_categories, products.c.category == product_categories.c.code
    ).where(products.c.id == product_id)
    result = await conn.execute(query)
    product = result.mappings().first()
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    return {"ok": True, "data": jsonable_encoder(product)}
@router.post("/create")
async def create_product(
    payload: ProductCreate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product:create"])),
) -> dict:
    now = datetime.utcnow()
    res = await conn.execute(
        insert(products).values(
            name=payload.name,
            category=payload.category,
            price=payload.price,
            stock=payload.stock,
            cold_chain_type=payload.cold_chain_type,
            rating=0,
            sales=0,
            sales_amount=0,
            description=payload.description or "",
            image_url=payload.image_url,
            created_at=now,
            updated_at=now,
        )
    )
    product_id = res.lastrowid
    result = await conn.execute(select(products).where(products.c.id == product_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
@router.patch("/{product_id:int}")
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product:update"])),
) -> dict:
    result = await conn.execute(select(products.c.id).where(products.c.id == product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="商品不存在")
    values = payload.model_dump(exclude_none=True)
    if "description" in values and values["description"] is None:
        values["description"] = ""
    values.pop("rating", None)
    values.pop("sales", None)
    if values:
        values["updated_at"] = datetime.utcnow()
        await conn.execute(update(products).where(products.c.id == product_id).values(**values))
    result = await conn.execute(select(products).where(products.c.id == product_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}
@router.delete("/{product_id:int}")
async def delete_product(
    product_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product:delete"])),
) -> dict:
    result = await conn.execute(select(products.c.id).where(products.c.id == product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="商品不存在")
    await conn.execute(delete(products).where(products.c.id == product_id))
    return {"ok": True, "data": {"deleted": True}}
@router.post("/import")
async def import_products(
    payload: ProductsImport,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["product:import"])),
) -> dict:
    if not payload.items:
        return {"ok": True, "data": {"inserted": 0}}
    now = datetime.utcnow()
    rows = [
        dict(
            name=i.name,
            category=i.category,
            price=i.price,
            stock=i.stock,
            cold_chain_type=i.cold_chain_type,
            rating=0,
            sales=0,
            sales_amount=0,
            description=i.description or "",
            image_url=i.image_url,
            created_at=now,
            updated_at=now,
        )
        for i in payload.items
    ]
    await conn.execute(insert(products), rows)
    return {"ok": True, "data": {"inserted": len(rows)}}
