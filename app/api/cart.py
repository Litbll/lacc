from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.core.security import get_current_user
from sqlalchemy import delete as sql_delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.db.session import get_db
from app.db.tables import cart_items, carts, products, users
from app.schemas.cart import CartAddRequest


class CartUpdateRequest(BaseModel):
    product_id: int
    quantity: int


class CartRemoveRequest(BaseModel):
    product_id: int


router = APIRouter(prefix="/cart")


async def get_or_create_cart(conn: AsyncConnection, user_id: int) -> dict:
    result = await conn.execute(select(carts).where(carts.c.user_id == user_id).limit(1))
    cart = result.mappings().first()
    if cart:
        return cart
    res = await conn.execute(insert(carts).values(user_id=user_id))
    cart_id = res.lastrowid
    result = await conn.execute(select(carts).where(carts.c.id == cart_id))
    return result.mappings().first()


@router.post("/add")
async def add_to_cart(
    payload: CartAddRequest,
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    # Strict isolation: ignore payload.user_id if present, use current_user['id']
    user_id = int(current_user["id"])
    
    result = await conn.execute(select(products.c.id).where(products.c.id == payload.product_id))
    if not result.first():
        raise HTTPException(status_code=404, detail="Product not found")

    cart = await get_or_create_cart(conn, user_id)
    result = await conn.execute(
        select(cart_items)
        .where(cart_items.c.cart_id == cart["id"], cart_items.c.product_id == payload.product_id)
        .limit(1)
    )
    item = result.mappings().first()
    if item:
        await conn.execute(
            update(cart_items)
            .where(cart_items.c.id == item["id"])
            .values(quantity=item["quantity"] + payload.quantity)
        )
    else:
        await conn.execute(
            insert(cart_items).values(
                cart_id=cart["id"], product_id=payload.product_id, quantity=payload.quantity
            )
        )
    return {"ok": True, "data": {"cart_id": cart["id"]}}


@router.get("")
async def get_cart(
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    user_id = int(current_user["id"])
    result = await conn.execute(select(carts).where(carts.c.user_id == user_id).limit(1))
    cart = result.mappings().first()
    if not cart:
        return {"ok": True, "data": {"user_id": user_id, "items": []}}

    result = await conn.execute(
        select(
            cart_items.c.product_id,
            products.c.name,
            products.c.image_url,
            products.c.stock,
            cart_items.c.quantity,
            products.c.price.label("unit_price"),
        )
        .select_from(cart_items.join(products, cart_items.c.product_id == products.c.id))
        .where(cart_items.c.cart_id == cart["id"])
    )
    items = [dict(row) for row in result.mappings().all()]
    return {"ok": True, "data": {"user_id": user_id, "items": items}}


@router.put("/update")
async def update_cart_item(
    payload: CartUpdateRequest,
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    user_id = int(current_user["id"])
    cart = await get_or_create_cart(conn, user_id)
    result = await conn.execute(
        select(cart_items)
        .where(cart_items.c.cart_id == cart["id"], cart_items.c.product_id == payload.product_id)
        .limit(1)
    )
    item = result.mappings().first()
    if not item:
        raise HTTPException(status_code=404, detail="购物车中无此商品")
    if payload.quantity <= 0:
        await conn.execute(
            sql_delete(cart_items).where(cart_items.c.id == item["id"])
        )
    else:
        await conn.execute(
            update(cart_items).where(cart_items.c.id == item["id"]).values(quantity=payload.quantity)
        )
    return {"ok": True}


@router.delete("/remove")
async def remove_cart_item(
    payload: CartRemoveRequest,
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    user_id = int(current_user["id"])
    cart = await get_or_create_cart(conn, user_id)
    await conn.execute(
        sql_delete(cart_items).where(
            cart_items.c.cart_id == cart["id"],
            cart_items.c.product_id == payload.product_id,
        )
    )
    return {"ok": True}


@router.delete("/clear")
async def clear_cart(
    conn: AsyncConnection = Depends(get_db),
    current_user: dict = Depends(get_current_user),
) -> dict:
    user_id = int(current_user["id"])
    result = await conn.execute(select(carts).where(carts.c.user_id == user_id).limit(1))
    cart = result.mappings().first()
    if cart:
        await conn.execute(sql_delete(cart_items).where(cart_items.c.cart_id == cart["id"]))
    return {"ok": True}

