from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import products

router = APIRouter(prefix="/products")


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    category: str = Field(..., min_length=1, max_length=64)
    price: float = Field(..., ge=0)
    stock: int = Field(0, ge=0)
    cold_chain_type: str = Field("normal", min_length=1, max_length=16)
    rating: float = Field(0, ge=0)
    sales: int = Field(0, ge=0)
    description: str = ""
    image_url: str | None = Field(None, max_length=255)


class ProductUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=128)
    category: str | None = Field(None, min_length=1, max_length=64)
    price: float | None = Field(None, ge=0)
    stock: int | None = Field(None, ge=0)
    cold_chain_type: str | None = Field(None, min_length=1, max_length=16)
    rating: float | None = Field(None, ge=0)
    sales: int | None = Field(None, ge=0)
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


@router.post("/create")
async def create_product(
    payload: ProductCreate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    now = datetime.utcnow()
    res = await conn.execute(
        insert(products).values(
            name=payload.name,
            category=payload.category,
            price=payload.price,
            stock=payload.stock,
            cold_chain_type=payload.cold_chain_type,
            rating=payload.rating,
            sales=payload.sales,
            description=payload.description or "",
            image_url=payload.image_url,
            created_at=now,
            updated_at=now,
        )
    )
    product_id = res.lastrowid
    result = await conn.execute(select(products).where(products.c.id == product_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}


@router.patch("/{product_id}")
async def update_product(
    product_id: int,
    payload: ProductUpdate,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    result = await conn.execute(select(products.c.id).where(products.c.id == product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Product not found")

    values = payload.model_dump(exclude_none=True)
    if "description" in values and values["description"] is None:
        values["description"] = ""
    if values:
        values["updated_at"] = datetime.utcnow()
        await conn.execute(update(products).where(products.c.id == product_id).values(**values))

    result = await conn.execute(select(products).where(products.c.id == product_id))
    return {"ok": True, "data": jsonable_encoder(result.mappings().first())}


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
) -> dict:
    result = await conn.execute(select(products.c.id).where(products.c.id == product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Product not found")
    await conn.execute(delete(products).where(products.c.id == product_id))
    return {"ok": True, "data": {"deleted": True}}


@router.post("/import")
async def import_products(
    payload: ProductsImport,
    conn: AsyncConnection = Depends(get_db),
    _admin=Depends(get_current_admin),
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
            rating=i.rating,
            sales=i.sales,
            description=i.description or "",
            image_url=i.image_url,
            created_at=now,
            updated_at=now,
        )
        for i in payload.items
    ]
    await conn.execute(insert(products), rows)
    return {"ok": True, "data": {"inserted": len(rows)}}
