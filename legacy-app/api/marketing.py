from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import func, insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.rbac import require_permissions
from app.core.security import get_current_user
from app.db.session import get_db
from app.db.tables import coupon_issues, coupon_templates, marketing_campaigns, users

router_admin = APIRouter(prefix="/admin/marketing", tags=["营销管理"])
router_public = APIRouter(prefix="/marketing", tags=["营销"])
router = APIRouter(prefix="/coupons", tags=["优惠券"])

DEFAULT_EXPIRE_DAYS = 30


class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: str | None = None
    status: str = Field("draft", max_length=16)
    start_at: datetime | None = None
    end_at: datetime | None = None


class CampaignUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=128)
    description: str | None = None
    status: str | None = Field(None, max_length=16)
    start_at: datetime | None = None
    end_at: datetime | None = None


class CouponTemplateCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=128)
    coupon_type: str = Field(..., max_length=32)
    value: float = Field(..., ge=0)
    min_spend: float = Field(0, ge=0)
    max_discount: float | None = Field(None, ge=0)
    total_limit: int | None = Field(None, ge=0)
    per_user_limit: int | None = Field(None, ge=0)
    start_at: datetime | None = None
    end_at: datetime | None = None
    status: str = Field("active", max_length=16)


class CouponTemplateUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=128)
    coupon_type: str | None = Field(None, max_length=32)
    value: float | None = Field(None, ge=0)
    min_spend: float | None = Field(None, ge=0)
    max_discount: float | None = Field(None, ge=0)
    total_limit: int | None = Field(None, ge=0)
    per_user_limit: int | None = Field(None, ge=0)
    start_at: datetime | None = None
    end_at: datetime | None = None
    status: str | None = Field(None, max_length=16)


class CouponIssueCreate(BaseModel):
    user_id: int
    expires_at: datetime | None = None


@router_admin.get("/campaigns")
async def list_campaigns(
    _ctx=Depends(require_permissions(["marketing:campaign:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    rows = (await conn.execute(select(marketing_campaigns).order_by(marketing_campaigns.c.id.desc()))).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router_admin.post("/campaigns")
async def create_campaign(
    payload: CampaignCreate,
    _ctx=Depends(require_permissions(["marketing:campaign:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    res = await conn.execute(
        insert(marketing_campaigns).values(
            name=payload.name,
            description=payload.description,
            status=payload.status,
            start_at=payload.start_at,
            end_at=payload.end_at,
            created_at=now,
            updated_at=now,
        )
    )
    row = (await conn.execute(select(marketing_campaigns).where(marketing_campaigns.c.id == res.lastrowid))).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.patch("/campaigns/{campaign_id}")
async def update_campaign(
    campaign_id: int,
    payload: CampaignUpdate,
    _ctx=Depends(require_permissions(["marketing:campaign:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    values = payload.model_dump(exclude_none=True)
    if not values:
        return {"ok": True, "data": None}
    values["updated_at"] = datetime.utcnow()
    await conn.execute(update(marketing_campaigns).where(marketing_campaigns.c.id == campaign_id).values(**values))
    row = (await conn.execute(select(marketing_campaigns).where(marketing_campaigns.c.id == campaign_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="活动不存在")
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.get("/coupons")
async def list_coupon_templates(
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    rows = (await conn.execute(select(coupon_templates).order_by(coupon_templates.c.id.desc()))).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router_admin.post("/coupons")
async def create_coupon_template(
    payload: CouponTemplateCreate,
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    try:
        res = await conn.execute(
            insert(coupon_templates).values(
                code=payload.code,
                name=payload.name,
                coupon_type=payload.coupon_type,
                value=payload.value,
                min_spend=payload.min_spend,
                max_discount=payload.max_discount,
                total_limit=payload.total_limit,
                per_user_limit=payload.per_user_limit,
                issued_count=0,
                used_count=0,
                start_at=payload.start_at,
                end_at=payload.end_at,
                status=payload.status,
                created_at=now,
                updated_at=now,
            )
        )
    except Exception:
        raise HTTPException(status_code=400, detail="优惠券模板创建失败（code 可能重复）")
    row = (await conn.execute(select(coupon_templates).where(coupon_templates.c.id == res.lastrowid))).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.patch("/coupons/{template_id}")
async def update_coupon_template(
    template_id: int,
    payload: CouponTemplateUpdate,
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    values = payload.model_dump(exclude_none=True)
    if not values:
        return {"ok": True, "data": None}
    values["updated_at"] = datetime.utcnow()
    await conn.execute(update(coupon_templates).where(coupon_templates.c.id == template_id).values(**values))
    row = (await conn.execute(select(coupon_templates).where(coupon_templates.c.id == template_id))).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="优惠券模板不存在")
    return {"ok": True, "data": jsonable_encoder(row)}


@router_admin.get("/coupons/{template_id}/issues")
async def list_coupon_issues(
    template_id: int,
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    rows = (
        await conn.execute(
            select(coupon_issues).where(coupon_issues.c.template_id == template_id).order_by(coupon_issues.c.id.desc())
        )
    ).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router_admin.post("/coupons/{template_id}/issues")
async def issue_coupon(
    template_id: int,
    payload: CouponIssueCreate,
    _ctx=Depends(require_permissions(["marketing:coupon:manage"])),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    template = (
        await conn.execute(select(coupon_templates).where(coupon_templates.c.id == template_id))
    ).mappings().first()
    if not template:
        raise HTTPException(status_code=404, detail="优惠券不存在")
    if template["status"] != "active":
        raise HTTPException(status_code=409, detail="优惠券未启用")

    user_row = (await conn.execute(select(users.c.id).where(users.c.id == payload.user_id))).first()
    if not user_row:
        raise HTTPException(status_code=404, detail="用户不存在")

    if template.get("total_limit") is not None and int(template["issued_count"]) >= int(template["total_limit"]):
        raise HTTPException(status_code=409, detail="优惠券已领完")

    if template.get("per_user_limit") is not None:
        cnt = (
            await conn.execute(
                select(func.count(coupon_issues.c.id)).where(
                    coupon_issues.c.template_id == template_id, coupon_issues.c.user_id == payload.user_id
                )
            )
        ).scalar()
        if int(cnt or 0) >= int(template["per_user_limit"]):
            raise HTTPException(status_code=409, detail="超过单人领取上限")

    expires_at = payload.expires_at or template.get("end_at") or (now + timedelta(days=DEFAULT_EXPIRE_DAYS))
    res = await conn.execute(
        insert(coupon_issues).values(
            template_id=template_id,
            user_id=int(payload.user_id),
            status="unused",
            issued_at=now,
            expires_at=expires_at,
        )
    )
    await conn.execute(
        update(coupon_templates)
        .where(coupon_templates.c.id == template_id)
        .values(issued_count=coupon_templates.c.issued_count + 1)
    )
    row = (await conn.execute(select(coupon_issues).where(coupon_issues.c.id == res.lastrowid))).mappings().first()
    return {"ok": True, "data": jsonable_encoder(row)}


@router_public.get("/campaigns")
async def list_public_campaigns(
    limit: int = 20,
    offset: int = 0,
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    query = select(marketing_campaigns).where(marketing_campaigns.c.status == "active")
    query = query.where((marketing_campaigns.c.start_at.is_(None)) | (marketing_campaigns.c.start_at <= now))
    query = query.where((marketing_campaigns.c.end_at.is_(None)) | (marketing_campaigns.c.end_at >= now))
    rows = (
        await conn.execute(query.order_by(marketing_campaigns.c.start_at.desc()).offset(offset).limit(limit))
    ).mappings().all()
    return {"ok": True, "data": jsonable_encoder(rows)}


@router.get("/available")
async def list_available_coupons(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    query = select(coupon_templates).where(coupon_templates.c.status == "active")
    query = query.where((coupon_templates.c.start_at.is_(None)) | (coupon_templates.c.start_at <= now))
    query = query.where((coupon_templates.c.end_at.is_(None)) | (coupon_templates.c.end_at >= now))
    templates = (await conn.execute(query.order_by(coupon_templates.c.id.desc()))).mappings().all()

    claimed_result = await conn.execute(
        select(coupon_issues.c.template_id, func.count(coupon_issues.c.id))
        .where(coupon_issues.c.user_id == int(user["id"]))
        .group_by(coupon_issues.c.template_id)
    )
    claimed_map = {int(r[0]): int(r[1]) for r in claimed_result.all()}

    data = []
    for t in templates:
        data.append(
            {
                **dict(t),
                "claimed_count": claimed_map.get(int(t["id"]), 0),
            }
        )
    return {"ok": True, "data": jsonable_encoder(data)}


@router.get("/me")
async def list_my_coupons(
    status: str | None = None,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    query = (
        select(coupon_issues, coupon_templates.c.name, coupon_templates.c.coupon_type, coupon_templates.c.value, coupon_templates.c.min_spend)
        .select_from(coupon_issues.join(coupon_templates, coupon_templates.c.id == coupon_issues.c.template_id))
        .where(coupon_issues.c.user_id == int(user["id"]))
        .order_by(coupon_issues.c.id.desc())
    )
    if status:
        query = query.where(coupon_issues.c.status == status)
    rows = (await conn.execute(query)).mappings().all()

    for row in rows:
        if row.get("expires_at") and row["expires_at"] < now and row["status"] == "unused":
            await conn.execute(
                update(coupon_issues)
                .where(coupon_issues.c.id == row["id"])
                .values(status="expired")
            )
            row["status"] = "expired"

    return {"ok": True, "data": jsonable_encoder(rows)}


@router.get("/me/summary")
async def my_coupon_summary(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    result = await conn.execute(
        select(coupon_issues.c.status, func.count(coupon_issues.c.id))
        .where(coupon_issues.c.user_id == int(user["id"]))
        .group_by(coupon_issues.c.status)
    )
    stats = {str(r[0]): int(r[1]) for r in result.all()}
    return {"ok": True, "data": stats}


@router.post("/{template_id}/claim")
async def claim_coupon(
    template_id: int,
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    now = datetime.utcnow()
    template = (
        await conn.execute(select(coupon_templates).where(coupon_templates.c.id == template_id))
    ).mappings().first()
    if not template:
        raise HTTPException(status_code=404, detail="优惠券不存在")
    if template["status"] != "active":
        raise HTTPException(status_code=409, detail="优惠券未启用")
    if template.get("start_at") and template["start_at"] > now:
        raise HTTPException(status_code=409, detail="优惠券未开始")
    if template.get("end_at") and template["end_at"] < now:
        raise HTTPException(status_code=409, detail="优惠券已过期")

    if template.get("total_limit") is not None and int(template["issued_count"]) >= int(template["total_limit"]):
        raise HTTPException(status_code=409, detail="优惠券已领完")

    if template.get("per_user_limit") is not None:
        cnt = (
            await conn.execute(
                select(func.count(coupon_issues.c.id)).where(
                    coupon_issues.c.template_id == template_id, coupon_issues.c.user_id == int(user["id"])
                )
            )
        ).scalar()
        if int(cnt or 0) >= int(template["per_user_limit"]):
            raise HTTPException(status_code=409, detail="超过单人领取上限")

    expires_at = template.get("end_at") or (now + timedelta(days=DEFAULT_EXPIRE_DAYS))
    res = await conn.execute(
        insert(coupon_issues).values(
            template_id=template_id,
            user_id=int(user["id"]),
            status="unused",
            issued_at=now,
            expires_at=expires_at,
        )
    )
    await conn.execute(
        update(coupon_templates)
        .where(coupon_templates.c.id == template_id)
        .values(issued_count=coupon_templates.c.issued_count + 1)
    )
    return {"ok": True, "data": {"issue_id": res.lastrowid}}
