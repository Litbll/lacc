from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import get_db
from app.db.tables import products

router = APIRouter(prefix="/products")


@router.get("/list")
async def list_products(
    category: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    limit: int = 50,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = select(products)
    if category:
        query = query.where(products.c.category == category)
    if search:
        query = query.where(products.c.name.ilike(f"%{search}%"))
    if sort == "price":
        query = query.order_by(products.c.price)
    elif sort == "sales":
        query = query.order_by(products.c.sales.desc())
    elif sort == "rating":
        query = query.order_by(products.c.rating.desc())
    result = await conn.execute(query.offset(offset).limit(limit))
    data = result.mappings().all()
    return {"ok": True, "data": jsonable_encoder(data)}


@router.get("/{product_id}")
async def get_product(product_id: int, conn: AsyncConnection = Depends(get_db)) -> dict:
    result = await conn.execute(select(products).where(products.c.id == product_id))
    product = result.mappings().first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"ok": True, "data": jsonable_encoder(product)}
