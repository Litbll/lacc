from __future__ import annotations

import io
import mimetypes
import os
from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin, get_current_user
from app.core.storage import ensure_bucket, presign_get_url, public_object_url, get_minio_client
from app.db.session import get_db
from app.db.tables import user_profiles

router = APIRouter(prefix="/files", tags=["文件/图片"])

MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


def _ext_from_upload(file: UploadFile) -> str:
    filename = file.filename or ""
    _, ext = os.path.splitext(filename)
    ext = ext.lower().lstrip(".")
    if ext in {"jpg", "jpeg", "png", "webp"}:
        return "jpg" if ext == "jpeg" else ext
    ctype = (file.content_type or "").lower()
    guessed = mimetypes.guess_extension(ctype) or ""
    guessed = guessed.lower().lstrip(".")
    if guessed in {"jpg", "jpeg", "png", "webp"}:
        return "jpg" if guessed == "jpeg" else guessed
    return "jpg"


async def _read_upload(file: UploadFile, max_bytes: int) -> bytes:
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="文件为空")
    if len(data) > max_bytes:
        raise HTTPException(status_code=413, detail=f"文件过大（>{max_bytes // 1024 // 1024}MB）")
    return data


class PublicImageOut(BaseModel):
    object_key: str
    url: str


@router.post("/public-image")
async def upload_public_image(
    image: UploadFile = File(...),
    _admin=Depends(get_current_admin),
) -> dict:
    ctype = (image.content_type or "").lower()
    if ctype not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG/WebP 图片")

    content = await _read_upload(image, MAX_IMAGE_BYTES)
    ext = _ext_from_upload(image)
    now = datetime.utcnow()
    object_key = f"products/{now:%Y}/{now:%m}/{uuid4().hex}.{ext}"

    from app.core.config import settings

    ensure_bucket(settings.minio_public_bucket)
    client = get_minio_client()
    client.put_object(
        settings.minio_public_bucket,
        object_key,
        io.BytesIO(content),
        length=len(content),
        content_type=ctype,
    )
    out = PublicImageOut(
        object_key=object_key,
        url=public_object_url(settings.minio_public_bucket, object_key),
    )
    return {"ok": True, "data": jsonable_encoder(out)}


class AvatarOut(BaseModel):
    object_key: str


@router.post("/avatar")
async def upload_avatar(
    image: UploadFile = File(...),
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    ctype = (image.content_type or "").lower()
    if ctype not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="仅支持 JPG/PNG/WebP 图片")

    content = await _read_upload(image, max_bytes=2 * 1024 * 1024)
    ext = _ext_from_upload(image)
    now = datetime.utcnow()
    object_key = f"avatars/u{int(user['id'])}/{uuid4().hex}.{ext}"

    from app.core.config import settings

    ensure_bucket(settings.minio_private_bucket)
    client = get_minio_client()
    client.put_object(
        settings.minio_private_bucket,
        object_key,
        io.BytesIO(content),
        length=len(content),
        content_type=ctype,
    )

    # upsert user_profiles
    existing = (
        await conn.execute(select(user_profiles.c.user_id).where(user_profiles.c.user_id == int(user["id"])))
    ).first()
    if existing:
        await conn.execute(
            update(user_profiles)
            .where(user_profiles.c.user_id == int(user["id"]))
            .values(avatar_object_key=object_key, updated_at=now)
        )
    else:
        await conn.execute(
            insert(user_profiles).values(
                user_id=int(user["id"]),
                avatar_object_key=object_key,
                created_at=now,
                updated_at=now,
            )
        )

    out = AvatarOut(object_key=object_key)
    return {"ok": True, "data": jsonable_encoder(out)}


@router.get("/avatar/url")
async def get_my_avatar_url(
    user: dict = Depends(get_current_user),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    row = (
        await conn.execute(
            select(user_profiles.c.avatar_object_key).where(user_profiles.c.user_id == int(user["id"]))
        )
    ).first()
    object_key = (row[0] if row else None) or ""
    if not object_key:
        return {"ok": True, "data": {"url": None}}

    from app.core.config import settings

    url = presign_get_url(settings.minio_private_bucket, object_key, minutes=10)
    return {"ok": True, "data": {"url": url}}

