from __future__ import annotations
import random
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import delete, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection
from app.core.rbac import require_permissions
from app.db.session import get_db
from app.db.tables import (
    admin_accounts,
    delivery_points,
    product_categories,
    products,
    procurement_alerts,
    procurement_category_rules,
    procurement_category_staff,
    procurement_order_items,
    procurement_orders,
    procurement_receipt_items,
    procurement_receipts,
    procurement_request_items,
    procurement_requests,
)
from app.services.inventory_service import InventoryDelta, apply_inventory_delta
router = APIRouter(prefix="/admin/procurement", tags=["采购管理"])
@router.get("/staff-options")
async def list_staff_options(
    _ctx=Depends(require_permissions(["procurement:rule:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(
        select(
            admin_accounts.c.id,
            admin_accounts.c.username,
            admin_accounts.c.display_name,
            admin_accounts.c.department_id,
        )
        .where(admin_accounts.c.is_active == True)
        .order_by(admin_accounts.c.display_name, admin_accounts.c.username)
    )
    data = [
        {
            "id": int(r[0]),
            "username": str(r[1]),
            "display_name": str(r[2]),
            "department_id": r[3],
        }
        for r in result.all()
    ]
    return {"ok": True, "data": jsonable_encoder(data)}
@router.get("/delivery-points")
async def list_procurement_delivery_points(
    _ctx=Depends(require_permissions(["procurement:order:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(
        select(delivery_points.c.id, delivery_points.c.name)
        .where(delivery_points.c.status == "active")
        .order_by(delivery_points.c.id)
    )
    data = [{"id": int(r[0]), "name": str(r[1])} for r in result.all()]
    return {"ok": True, "data": jsonable_encoder(data)}
def _gen_no(prefix: str) -> str:
    return f"{prefix}{datetime.utcnow():%Y%m%d%H%M%S}{random.randint(100, 999)}"
def _is_super(ctx: dict) -> bool:
    perms = set(ctx.get("permissions") or [])
    roles = set(ctx.get("role_codes") or [])
    return "*" in perms or "super_admin" in roles or ctx.get("account", {}).get("role") == "admin"
async def _accessible_categories(conn: AsyncConnection, admin_id: int) -> set[str]:
    categories: set[str] = set()
    manager_rows = await conn.execute(
        select(procurement_category_rules.c.category_code).where(procurement_category_rules.c.manager_id == admin_id)
    )
    categories.update({str(r[0]) for r in manager_rows.all()})
    staff_rows = await conn.execute(
        select(procurement_category_staff.c.category_code).where(procurement_category_staff.c.admin_id == admin_id)
    )
    categories.update({str(r[0]) for r in staff_rows.all()})
    if categories:
        return categories
    rule_exists = (await conn.execute(select(procurement_category_rules.c.id).limit(1))).first()
    staff_exists = (await conn.execute(select(procurement_category_staff.c.category_code).limit(1))).first()
    if rule_exists or staff_exists:
        return categories
    fallback_rows = await conn.execute(
        select(product_categories.c.code).where(product_categories.c.is_active == True)
    )
    categories.update({str(r[0]) for r in fallback_rows.all()})
    return categories
async def _ensure_category_access(
    ctx: dict,
    category_code: str,
    conn: AsyncConnection,
    *,
    manager_only: bool = False,
) -> None:
    if _is_super(ctx):
        return
    admin_id = int(ctx["account"]["id"])
    if manager_only:
        row = (
            await conn.execute(
                select(procurement_category_rules.c.id).where(
                    procurement_category_rules.c.category_code == category_code,
                    procurement_category_rules.c.manager_id == admin_id,
                )
            )
        ).first()
        if row:
            return
        raise HTTPException(status_code=403, detail="当前账号不是该门类负责人")
    categories = await _accessible_categories(conn, admin_id)
    if category_code not in categories:
        raise HTTPException(status_code=403, detail="当前账号无权处理该门类")
class CategoryRuleUpdate(BaseModel):
    threshold: int = Field(..., ge=0)
    manager_id: int | None = None
class CategoryStaffUpdate(BaseModel):
    admin_ids: list[int] = Field(default_factory=list)
class ProcurementItem(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)
class ProcurementRequestCreate(BaseModel):
    category_code: str
    items: list[ProcurementItem] = Field(default_factory=list)
    remark: str | None = None
class AlertToRequest(BaseModel):
    quantity: int = Field(..., gt=0)
    remark: str | None = None
class ReceiptItemIn(BaseModel):
    product_id: int
    actual_qty: int = Field(..., ge=0)
class ReceiptCreate(BaseModel):
    delivery_point_id: int | None = None
    items: list[ReceiptItemIn] = Field(default_factory=list)
class ReceiptVerify(BaseModel):
    approved: bool = True
async def _default_delivery_point(conn: AsyncConnection) -> int:
    row = (
        await conn.execute(
            select(delivery_points.c.id)
            .where(delivery_points.c.status == "active")
            .order_by(delivery_points.c.id)
            .limit(1)
        )
    ).first()
    return int(row[0]) if row else 0
@router.get("/categories")
async def list_category_rules(
    _ctx=Depends(require_permissions(["procurement:rule:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    cats = (await conn.execute(select(product_categories).order_by(product_categories.c.sort_order))).mappings().all()
    rules = (
        await conn.execute(select(procurement_category_rules).order_by(procurement_category_rules.c.category_code))
    ).mappings().all()
    rule_map = {str(r["category_code"]): dict(r) for r in rules}
    staff_result = await conn.execute(
        select(procurement_category_staff.c.category_code, admin_accounts.c.id, admin_accounts.c.display_name)
        .select_from(
            procurement_category_staff.join(
                admin_accounts, admin_accounts.c.id == procurement_category_staff.c.admin_id
            )
        )
        .order_by(procurement_category_staff.c.category_code)
    )
    staff_map: dict[str, list[dict]] = {}
    for row in staff_result.mappings().all():
        staff_map.setdefault(str(row["category_code"]), []).append(
            {"id": int(row["id"]), "display_name": str(row["display_name"])}
        )
    data = []
    for c in cats:
        code = str(c["code"])
        rule = rule_map.get(code, {})
        manager_name = None
        if rule.get("manager_id"):
            mgr = (
                await conn.execute(
                    select(admin_accounts.c.display_name).where(admin_accounts.c.id == int(rule["manager_id"]))
                )
            ).first()
            manager_name = mgr[0] if mgr else None
        data.append(
            {
                "code": code,
                "name": c["name"],
                "threshold": int(rule.get("threshold") or 0),
                "manager_id": rule.get("manager_id"),
                "manager_name": manager_name,
                "staff": staff_map.get(code, []),
            }
        )
    return {"ok": True, "data": jsonable_encoder(data)}
@router.get("/categories/options")
async def list_category_options(
    _ctx=Depends(require_permissions(["procurement:request:create"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    cats = (
        await conn.execute(
            select(product_categories.c.code, product_categories.c.name)
            .where(product_categories.c.is_active == True)
            .order_by(product_categories.c.sort_order, product_categories.c.id)
        )
    ).all()
    if not _is_super(_ctx):
        categories = await _accessible_categories(conn, int(_ctx["account"]["id"]))
        if not categories:
            return {"ok": True, "data": []}
        cats = [c for c in cats if str(c[0]) in categories]
    data = [{"code": str(c[0]), "name": str(c[1])} for c in cats]
    return {"ok": True, "data": jsonable_encoder(data)}
@router.put("/categories/{category_code}")
async def update_category_rule(
    category_code: str,
    payload: CategoryRuleUpdate,
    _ctx=Depends(require_permissions(["procurement:rule:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    cat = (
        await conn.execute(select(product_categories.c.id).where(product_categories.c.code == category_code))
    ).first()
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")
    now = datetime.utcnow()
    existing = (
        await conn.execute(
            select(procurement_category_rules.c.id).where(
                procurement_category_rules.c.category_code == category_code
            )
        )
    ).first()
    if existing:
        await conn.execute(
            update(procurement_category_rules)
            .where(procurement_category_rules.c.category_code == category_code)
            .values(threshold=payload.threshold, manager_id=payload.manager_id, updated_at=now)
        )
    else:
        await conn.execute(
            insert(procurement_category_rules).values(
                category_code=category_code,
                threshold=payload.threshold,
                manager_id=payload.manager_id,
                created_at=now,
                updated_at=now,
            )
        )
    return {"ok": True, "data": {"category_code": category_code, "threshold": payload.threshold}}
@router.put("/categories/{category_code}/staff")
async def update_category_staff(
    category_code: str,
    payload: CategoryStaffUpdate,
    _ctx=Depends(require_permissions(["procurement:rule:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    await conn.execute(
        delete(procurement_category_staff).where(procurement_category_staff.c.category_code == category_code)
    )
    if payload.admin_ids:
        await conn.execute(
            insert(procurement_category_staff),
            [
                {"category_code": category_code, "admin_id": int(admin_id)}
                for admin_id in payload.admin_ids
            ],
        )
    return {"ok": True, "data": {"category_code": category_code, "staff_ids": payload.admin_ids}}
@router.get("/alerts")
async def list_alerts(
    status: str | None = None,
    _ctx=Depends(require_permissions(["procurement:alert:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(
            procurement_alerts,
            products.c.name.label("product_name"),
            products.c.category.label("product_category"),
            product_categories.c.name.label("product_category_name"),
        )
        .select_from(
            procurement_alerts.join(products, products.c.id == procurement_alerts.c.product_id).outerjoin(
                product_categories, products.c.category == product_categories.c.code
            )
        )
        .order_by(procurement_alerts.c.created_at.desc())
    )
    if status:
        query = query.where(procurement_alerts.c.status == status)
    if not _is_super(_ctx):
        categories = await _accessible_categories(conn, int(_ctx["account"]["id"]))
        if not categories:
            return {"ok": True, "data": []}
        query = query.where(procurement_alerts.c.category_code.in_(categories))
    rows = (await conn.execute(query)).mappings().all()
    category_codes = {str(r["category_code"]) for r in rows}
    manager_map: dict[str, dict | None] = {}
    staff_map: dict[str, list[dict]] = {}
    if category_codes:
        manager_result = await conn.execute(
            select(
                procurement_category_rules.c.category_code,
                admin_accounts.c.id,
                admin_accounts.c.display_name,
            )
            .select_from(
                procurement_category_rules.outerjoin(
                    admin_accounts, admin_accounts.c.id == procurement_category_rules.c.manager_id
                )
            )
            .where(procurement_category_rules.c.category_code.in_(category_codes))
        )
        for row in manager_result.mappings().all():
            manager_map[str(row["category_code"])] = (
                {"id": int(row["id"]), "display_name": str(row["display_name"])} if row.get("id") else None
            )
        staff_result = await conn.execute(
            select(
                procurement_category_staff.c.category_code,
                admin_accounts.c.id,
                admin_accounts.c.display_name,
            )
            .select_from(
                procurement_category_staff.join(
                    admin_accounts, admin_accounts.c.id == procurement_category_staff.c.admin_id
                )
            )
            .where(procurement_category_staff.c.category_code.in_(category_codes))
        )
        for row in staff_result.mappings().all():
            staff_map.setdefault(str(row["category_code"]), []).append(
                {"id": int(row["id"]), "display_name": str(row["display_name"])}
            )
    data = []
    for row in rows:
        code = str(row["category_code"])
        data.append(
            {
                **dict(row),
                "manager": manager_map.get(code),
                "staff": staff_map.get(code, []),
            }
        )
    return {"ok": True, "data": jsonable_encoder(data)}
@router.post("/alerts/{alert_id}/ack")
async def acknowledge_alert(
    alert_id: int,
    _ctx=Depends(require_permissions(["procurement:alert:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_alerts).where(procurement_alerts.c.id == alert_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="提醒不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn)
    await conn.execute(
        update(procurement_alerts)
        .where(procurement_alerts.c.id == alert_id)
        .values(status="acknowledged", updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": alert_id, "status": "acknowledged"}}
@router.post("/alerts/{alert_id}/request")
async def request_from_alert(
    alert_id: int,
    payload: AlertToRequest,
    _ctx=Depends(require_permissions(["procurement:request:create"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_alerts).where(procurement_alerts.c.id == alert_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="提醒不存在")
    if row["status"] not in {"pending", "acknowledged"}:
        raise HTTPException(status_code=409, detail="当前提醒无法发起采购")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn)
    now = datetime.utcnow()
    request_no = _gen_no("PR")
    req_res = await conn.execute(
        insert(procurement_requests).values(
            request_no=request_no,
            category_code=row["category_code"],
            requester_id=int(_ctx["account"]["id"]),
            status="pending",
            remark=payload.remark,
            created_at=now,
            updated_at=now,
        )
    )
    request_id = int(req_res.lastrowid)
    await conn.execute(
        insert(procurement_request_items).values(
            request_id=request_id,
            product_id=int(row["product_id"]),
            quantity=payload.quantity,
        )
    )
    await conn.execute(
        update(procurement_alerts)
        .where(procurement_alerts.c.id == alert_id)
        .values(status="requested", updated_at=now)
    )
    return {"ok": True, "data": {"request_id": request_id, "request_no": request_no}}
async def _request_items(conn: AsyncConnection, request_id: int) -> list[dict]:
    result = await conn.execute(
        select(
            procurement_request_items.c.product_id,
            procurement_request_items.c.quantity,
            products.c.name.label("product_name"),
        )
        .select_from(procurement_request_items.join(products, products.c.id == procurement_request_items.c.product_id))
        .where(procurement_request_items.c.request_id == request_id)
    )
    return [dict(r) for r in result.mappings().all()]
@router.get("/requests")
async def list_requests(
    status: str | None = None,
    _ctx=Depends(require_permissions(["procurement:request:create"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(procurement_requests, product_categories.c.name.label("category_name"))
        .select_from(
            procurement_requests.outerjoin(product_categories, procurement_requests.c.category_code == product_categories.c.code)
        )
        .order_by(procurement_requests.c.created_at.desc())
    )
    if status:
        query = query.where(procurement_requests.c.status == status)
    if not _is_super(_ctx):
        categories = await _accessible_categories(conn, int(_ctx["account"]["id"]))
        if not categories:
            return {"ok": True, "data": []}
        query = query.where(procurement_requests.c.category_code.in_(categories))
    rows = (await conn.execute(query)).mappings().all()
    data = []
    for r in rows:
        items = await _request_items(conn, int(r["id"]))
        data.append({**dict(r), "items": items})
    return {"ok": True, "data": jsonable_encoder(data)}
@router.post("/requests")
async def create_request(
    payload: ProcurementRequestCreate,
    _ctx=Depends(require_permissions(["procurement:request:create"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    if not payload.items:
        raise HTTPException(status_code=400, detail="至少包含一个商品")
    await _ensure_category_access(_ctx, payload.category_code, conn)
    now = datetime.utcnow()
    request_no = _gen_no("PR")
    res = await conn.execute(
        insert(procurement_requests).values(
            request_no=request_no,
            category_code=payload.category_code,
            requester_id=int(_ctx["account"]["id"]),
            status="pending",
            remark=payload.remark,
            created_at=now,
            updated_at=now,
        )
    )
    request_id = int(res.lastrowid)
    await conn.execute(
        insert(procurement_request_items),
        [
            {"request_id": request_id, "product_id": int(it.product_id), "quantity": int(it.quantity)}
            for it in payload.items
        ],
    )
    return {"ok": True, "data": {"request_id": request_id, "request_no": request_no}}
@router.post("/requests/{request_id}/approve")
async def approve_request(
    request_id: int,
    _ctx=Depends(require_permissions(["procurement:request:approve"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_requests).where(procurement_requests.c.id == request_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="采购申请不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn, manager_only=True)
    if row["status"] != "pending":
        raise HTTPException(status_code=409, detail="采购申请已处理")
    now = datetime.utcnow()
    await conn.execute(
        update(procurement_requests)
        .where(procurement_requests.c.id == request_id)
        .values(status="approved", updated_at=now)
    )
    order_no = _gen_no("PO")
    order_res = await conn.execute(
        insert(procurement_orders).values(
            order_no=order_no,
            request_id=request_id,
            category_code=row["category_code"],
            status="pending",
            created_at=now,
            updated_at=now,
        )
    )
    order_id = int(order_res.lastrowid)
    items = await _request_items(conn, request_id)
    if items:
        await conn.execute(
            insert(procurement_order_items),
            [{"order_id": order_id, "product_id": int(i["product_id"]), "quantity": int(i["quantity"])} for i in items],
        )
    return {"ok": True, "data": {"order_id": order_id, "order_no": order_no}}
@router.post("/requests/{request_id}/reject")
async def reject_request(
    request_id: int,
    _ctx=Depends(require_permissions(["procurement:request:approve"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_requests).where(procurement_requests.c.id == request_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="采购申请不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn, manager_only=True)
    if row["status"] != "pending":
        raise HTTPException(status_code=409, detail="采购申请已处理")
    await conn.execute(
        update(procurement_requests)
        .where(procurement_requests.c.id == request_id)
        .values(status="rejected", updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": request_id, "status": "rejected"}}
async def _order_items(conn: AsyncConnection, order_id: int) -> list[dict]:
    result = await conn.execute(
        select(
            procurement_order_items.c.product_id,
            procurement_order_items.c.quantity,
            products.c.name.label("product_name"),
        )
        .select_from(procurement_order_items.join(products, products.c.id == procurement_order_items.c.product_id))
        .where(procurement_order_items.c.order_id == order_id)
    )
    return [dict(r) for r in result.mappings().all()]
async def _receipt_items(conn: AsyncConnection, receipt_id: int) -> list[dict]:
    result = await conn.execute(
        select(
            procurement_receipt_items.c.product_id,
            procurement_receipt_items.c.expected_qty,
            procurement_receipt_items.c.actual_qty,
            products.c.name.label("product_name"),
        )
        .select_from(
            procurement_receipt_items.join(products, products.c.id == procurement_receipt_items.c.product_id)
        )
        .where(procurement_receipt_items.c.receipt_id == receipt_id)
    )
    return [dict(r) for r in result.mappings().all()]
@router.get("/orders")
async def list_orders(
    status: str | None = None,
    _ctx=Depends(require_permissions(["procurement:order:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(procurement_orders, product_categories.c.name.label("category_name"))
        .select_from(
            procurement_orders.outerjoin(product_categories, procurement_orders.c.category_code == product_categories.c.code)
        )
        .order_by(procurement_orders.c.created_at.desc())
    )
    if status:
        query = query.where(procurement_orders.c.status == status)
    if not _is_super(_ctx):
        categories = await _accessible_categories(conn, int(_ctx["account"]["id"]))
        if not categories:
            return {"ok": True, "data": []}
        query = query.where(procurement_orders.c.category_code.in_(categories))
    rows = (await conn.execute(query)).mappings().all()
    data = []
    for r in rows:
        items = await _order_items(conn, int(r["id"]))
        data.append({**dict(r), "items": items})
    return {"ok": True, "data": jsonable_encoder(data)}
@router.get("/receipts")
async def list_receipts(
    status: str | None = None,
    _ctx=Depends(require_permissions(["procurement:receipt:verify"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = (
        select(
            procurement_receipts,
            procurement_orders.c.order_no,
            procurement_orders.c.category_code,
            product_categories.c.name.label("category_name"),
        )
        .select_from(
            procurement_receipts.join(procurement_orders, procurement_orders.c.id == procurement_receipts.c.order_id).outerjoin(
                product_categories, procurement_orders.c.category_code == product_categories.c.code
            )
        )
        .order_by(procurement_receipts.c.created_at.desc())
    )
    if status:
        query = query.where(procurement_receipts.c.status == status)
    if not _is_super(_ctx):
        categories = await _accessible_categories(conn, int(_ctx["account"]["id"]))
        if not categories:
            return {"ok": True, "data": []}
        query = query.where(procurement_orders.c.category_code.in_(categories))
    rows = (await conn.execute(query)).mappings().all()
    data = []
    for r in rows:
        items = await _receipt_items(conn, int(r["id"]))
        data.append({**dict(r), "items": items})
    return {"ok": True, "data": jsonable_encoder(data)}
@router.post("/orders/{order_id}/approve")
async def approve_order(
    order_id: int,
    _ctx=Depends(require_permissions(["procurement:order:approve"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_orders).where(procurement_orders.c.id == order_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="采购单不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn, manager_only=True)
    if row["status"] not in {"pending", "approved"}:
        raise HTTPException(status_code=409, detail="采购单状态不可审批")
    now = datetime.utcnow()
    await conn.execute(
        update(procurement_orders)
        .where(procurement_orders.c.id == order_id)
        .values(status="approved", approved_by=int(_ctx["account"]["id"]), approved_at=now, updated_at=now)
    )
    return {"ok": True, "data": {"id": order_id, "status": "approved"}}
@router.post("/orders/{order_id}/mark-ordered")
async def mark_ordered(
    order_id: int,
    _ctx=Depends(require_permissions(["procurement:order:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_orders).where(procurement_orders.c.id == order_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="采购单不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn)
    await conn.execute(
        update(procurement_orders)
        .where(procurement_orders.c.id == order_id)
        .values(status="ordered", updated_at=datetime.utcnow())
    )
    return {"ok": True, "data": {"id": order_id, "status": "ordered"}}
@router.post("/orders/{order_id}/receipts")
async def create_receipt(
    order_id: int,
    payload: ReceiptCreate,
    _ctx=Depends(require_permissions(["procurement:order:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(select(procurement_orders).where(procurement_orders.c.id == order_id))
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="采购单不存在")
    await _ensure_category_access(_ctx, str(row["category_code"]), conn)
    items = await _order_items(conn, order_id)
    if not items:
        raise HTTPException(status_code=409, detail="采购单缺少商品明细")
    now = datetime.utcnow()
    delivery_point_id = payload.delivery_point_id or await _default_delivery_point(conn)
    if delivery_point_id <= 0:
        raise HTTPException(status_code=400, detail="请先创建并启用配送点")
    receipt_res = await conn.execute(
        insert(procurement_receipts).values(
            order_id=order_id,
            delivery_point_id=delivery_point_id or None,
            received_by=int(_ctx["account"]["id"]),
            status="pending",
            created_at=now,
            updated_at=now,
        )
    )
    receipt_id = int(receipt_res.lastrowid)
    actual_map = {int(i.product_id): int(i.actual_qty) for i in payload.items}
    receipt_items = []
    for item in items:
        pid = int(item["product_id"])
        receipt_items.append(
            {
                "receipt_id": receipt_id,
                "product_id": pid,
                "expected_qty": int(item["quantity"]),
                "actual_qty": int(actual_map.get(pid, 0)),
            }
        )
    await conn.execute(insert(procurement_receipt_items), receipt_items)
    return {"ok": True, "data": {"receipt_id": receipt_id}}
@router.post("/receipts/{receipt_id}/verify")
async def verify_receipt(
    receipt_id: int,
    payload: ReceiptVerify,
    _ctx=Depends(require_permissions(["procurement:receipt:verify"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    receipt = (
        await conn.execute(select(procurement_receipts).where(procurement_receipts.c.id == receipt_id))
    ).mappings().first()
    if not receipt:
        raise HTTPException(status_code=404, detail="入库单不存在")
    order_row = (
        await conn.execute(
            select(procurement_orders.c.category_code).where(procurement_orders.c.id == receipt["order_id"])
        )
    ).first()
    if order_row:
        await _ensure_category_access(_ctx, str(order_row[0]), conn, manager_only=True)
    if receipt["status"] != "pending":
        raise HTTPException(status_code=409, detail="入库单已处理")
    now = datetime.utcnow()
    if payload.approved:
        items = (
            await conn.execute(
                select(procurement_receipt_items).where(procurement_receipt_items.c.receipt_id == receipt_id)
            )
        ).mappings().all()
        delivery_point_id = int(receipt.get("delivery_point_id") or 0)
        if delivery_point_id <= 0:
            delivery_point_id = await _default_delivery_point(conn)
        if delivery_point_id <= 0:
            raise HTTPException(status_code=400, detail="请先创建并启用配送点")
        for item in items:
            await apply_inventory_delta(
                conn,
                delivery_point_id=delivery_point_id,
                product_id=int(item["product_id"]),
                delta=InventoryDelta(on_hand_delta=int(item["actual_qty"]), reserved_delta=0),
                flow_type="procurement_in",
                source_order_id=None,
                remarks=f"procurement receipt {receipt_id}",
            )
        await conn.execute(
            update(procurement_receipts)
            .where(procurement_receipts.c.id == receipt_id)
            .values(status="verified", verified_by=int(_ctx["account"]["id"]), verified_at=now, updated_at=now)
        )
        await conn.execute(
            update(procurement_orders)
            .where(procurement_orders.c.id == receipt["order_id"])
            .values(status="received", updated_at=now)
        )
        return {"ok": True, "data": {"id": receipt_id, "status": "verified"}}
    await conn.execute(
        update(procurement_receipts)
        .where(procurement_receipts.c.id == receipt_id)
        .values(status="rejected", verified_by=int(_ctx["account"]["id"]), verified_at=now, updated_at=now)
    )
    return {"ok": True, "data": {"id": receipt_id, "status": "rejected"}}
