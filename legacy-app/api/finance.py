from __future__ import annotations

from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import finance_entries, finance_reconciliations, payments

router = APIRouter(prefix="/admin/finance", tags=["财务管理"])

VALID_ENTRY_TYPES = {"income", "cost", "adjustment"}


class FinanceEntryCreate(BaseModel):
    entry_type: str = Field(..., max_length=16)
    amount: float
    occurred_at: datetime | None = None
    notes: str | None = Field(None, max_length=255)
    source_type: str | None = Field(None, max_length=32)
    source_id: int | None = None


class FinanceReconciliationCreate(BaseModel):
    period_start: date
    period_end: date
    notes: str | None = Field(None, max_length=255)


class FinanceReconciliationClose(BaseModel):
    notes: str | None = Field(None, max_length=255)


def _normalize_range(start: date | None, end: date | None) -> tuple[date, date, datetime, datetime]:
    today = date.today()
    if end is None:
        end = today
    if start is None:
        start = end - timedelta(days=29)
    if start > end:
        raise HTTPException(status_code=400, detail="日期区间不合法")
    start_dt = datetime.combine(start, time.min)
    end_dt = datetime.combine(end, time.max)
    return start, end, start_dt, end_dt


async def _calc_totals(
    conn: AsyncConnection, start_dt: datetime, end_dt: datetime
) -> tuple[float, float, float, float]:
    income_from_payments = float(
        (
            await conn.execute(
                select(func.sum(payments.c.amount)).where(
                    payments.c.status == "paid",
                    payments.c.updated_at >= start_dt,
                    payments.c.updated_at <= end_dt,
                )
            )
        ).scalar()
        or 0.0
    )
    manual_income = float(
        (
            await conn.execute(
                select(func.sum(finance_entries.c.amount)).where(
                    finance_entries.c.entry_type == "income",
                    finance_entries.c.occurred_at >= start_dt,
                    finance_entries.c.occurred_at <= end_dt,
                )
            )
        ).scalar()
        or 0.0
    )
    cost_total = float(
        (
            await conn.execute(
                select(func.sum(finance_entries.c.amount)).where(
                    finance_entries.c.entry_type == "cost",
                    finance_entries.c.occurred_at >= start_dt,
                    finance_entries.c.occurred_at <= end_dt,
                )
            )
        ).scalar()
        or 0.0
    )
    adjustment_total = float(
        (
            await conn.execute(
                select(func.sum(finance_entries.c.amount)).where(
                    finance_entries.c.entry_type == "adjustment",
                    finance_entries.c.occurred_at >= start_dt,
                    finance_entries.c.occurred_at <= end_dt,
                )
            )
        ).scalar()
        or 0.0
    )
    income_total = income_from_payments + manual_income
    profit_total = income_total - cost_total + adjustment_total
    return income_total, cost_total, adjustment_total, profit_total


@router.get("/summary")
async def finance_summary(
    start: date | None = Query(None),
    end: date | None = Query(None),
    _ctx=Depends(require_permissions(["finance:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    start_date, end_date, start_dt, end_dt = _normalize_range(start, end)
    income_total, cost_total, adjustment_total, profit_total = await _calc_totals(conn, start_dt, end_dt)

    payment_rows = await conn.execute(
        select(func.date(payments.c.updated_at).label("day"), func.sum(payments.c.amount).label("income"))
        .where(
            payments.c.status == "paid",
            payments.c.updated_at >= start_dt,
            payments.c.updated_at <= end_dt,
        )
        .group_by("day")
    )
    payment_map = {str(r["day"]): float(r["income"] or 0.0) for r in payment_rows.mappings().all()}

    entry_rows = await conn.execute(
        select(
            func.date(finance_entries.c.occurred_at).label("day"),
            finance_entries.c.entry_type,
            func.sum(finance_entries.c.amount).label("amount"),
        )
        .where(
            finance_entries.c.occurred_at >= start_dt,
            finance_entries.c.occurred_at <= end_dt,
        )
        .group_by("day", finance_entries.c.entry_type)
    )
    entry_map: dict[str, dict[str, float]] = {}
    for row in entry_rows.mappings().all():
        day_key = str(row["day"])
        entry_map.setdefault(day_key, {})[str(row["entry_type"])] = float(row["amount"] or 0.0)

    daily = []
    cursor = start_date
    while cursor <= end_date:
        day_key = cursor.isoformat()
        income = float(payment_map.get(day_key, 0.0)) + float(entry_map.get(day_key, {}).get("income", 0.0))
        cost = float(entry_map.get(day_key, {}).get("cost", 0.0))
        adjustment = float(entry_map.get(day_key, {}).get("adjustment", 0.0))
        profit = income - cost + adjustment
        daily.append(
            {
                "date": day_key,
                "income": income,
                "cost": cost,
                "adjustment": adjustment,
                "profit": profit,
            }
        )
        cursor += timedelta(days=1)

    data = {
        "range": {"start": start_date, "end": end_date},
        "totals": {
            "income": income_total,
            "cost": cost_total,
            "adjustment": adjustment_total,
            "profit": profit_total,
        },
        "daily": daily,
    }
    return {"ok": True, "data": jsonable_encoder(data)}


@router.get("/entries")
async def list_entries(
    entry_type: str | None = None,
    start: date | None = Query(None),
    end: date | None = Query(None),
    limit: int = 50,
    offset: int = 0,
    _ctx=Depends(require_permissions(["finance:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    _, _, start_dt, end_dt = _normalize_range(start, end)
    query = select(finance_entries).where(
        finance_entries.c.occurred_at >= start_dt,
        finance_entries.c.occurred_at <= end_dt,
    )
    if entry_type:
        query = query.where(finance_entries.c.entry_type == entry_type)
    rows = (
        await conn.execute(
            query.order_by(finance_entries.c.occurred_at.desc()).offset(offset).limit(limit)
        )
    ).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router.post("/entries")
async def create_entry(
    payload: FinanceEntryCreate,
    admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["finance:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    entry_type = payload.entry_type.strip().lower()
    if entry_type not in VALID_ENTRY_TYPES:
        raise HTTPException(status_code=400, detail="不支持的财务类型")
    occurred_at = payload.occurred_at or datetime.utcnow()
    now = datetime.utcnow()
    res = await conn.execute(
        insert(finance_entries).values(
            entry_type=entry_type,
            source_type=payload.source_type,
            source_id=payload.source_id,
            amount=float(payload.amount),
            occurred_at=occurred_at,
            notes=payload.notes,
            created_by=int(admin["id"]),
            created_at=now,
            updated_at=now,
        )
    )
    row = (
        await conn.execute(select(finance_entries).where(finance_entries.c.id == res.lastrowid))
    ).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router.get("/reconciliations")
async def list_reconciliations(
    status: str | None = None,
    limit: int = 50,
    offset: int = 0,
    _ctx=Depends(require_permissions(["finance:read"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    query = select(finance_reconciliations)
    if status:
        query = query.where(finance_reconciliations.c.status == status)
    rows = (
        await conn.execute(
            query.order_by(finance_reconciliations.c.period_start.desc()).offset(offset).limit(limit)
        )
    ).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router.post("/reconciliations")
async def create_reconciliation(
    payload: FinanceReconciliationCreate,
    admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["finance:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    if payload.period_start > payload.period_end:
        raise HTTPException(status_code=400, detail="日期区间不合法")

    exists = (
        await conn.execute(
            select(finance_reconciliations.c.id).where(
                finance_reconciliations.c.period_start == payload.period_start,
                finance_reconciliations.c.period_end == payload.period_end,
            )
        )
    ).first()
    if exists:
        raise HTTPException(status_code=409, detail="该周期已存在对账记录")

    start_dt = datetime.combine(payload.period_start, time.min)
    end_dt = datetime.combine(payload.period_end, time.max)
    income_total, cost_total, adjustment_total, profit_total = await _calc_totals(conn, start_dt, end_dt)

    now = datetime.utcnow()
    res = await conn.execute(
        insert(finance_reconciliations).values(
            period_start=payload.period_start,
            period_end=payload.period_end,
            status="open",
            income_total=income_total,
            cost_total=cost_total,
            adjustment_total=adjustment_total,
            profit_total=profit_total,
            discrepancy_total=0.0,
            notes=payload.notes,
            created_by=int(admin["id"]),
            created_at=now,
            updated_at=now,
        )
    )
    row = (
        await conn.execute(select(finance_reconciliations).where(finance_reconciliations.c.id == res.lastrowid))
    ).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router.post("/reconciliations/{recon_id}/close")
async def close_reconciliation(
    recon_id: int,
    payload: FinanceReconciliationClose,
    admin=Depends(get_current_admin),
    _ctx=Depends(require_permissions(["finance:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(
            select(finance_reconciliations).where(finance_reconciliations.c.id == recon_id)
        )
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="对账记录不存在")
    if row["status"] == "closed":
        raise HTTPException(status_code=409, detail="对账记录已关闭")

    now = datetime.utcnow()
    await conn.execute(
        update(finance_reconciliations)
        .where(finance_reconciliations.c.id == recon_id)
        .values(
            status="closed",
            closed_by=int(admin["id"]),
            closed_at=now,
            notes=payload.notes if payload.notes is not None else row.get("notes"),
            updated_at=now,
        )
    )
    updated = (
        await conn.execute(
            select(finance_reconciliations).where(finance_reconciliations.c.id == recon_id)
        )
    ).mappings().first()
    return {"ok": True, "data": jsonable_encoder(updated)}
