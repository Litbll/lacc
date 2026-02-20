"""
AMap (高德) API Proxy – bypasses H5 CORS restrictions.
The consumer‑app calls our backend, which relays to restapi.amap.com.
"""
from fastapi import APIRouter, Query
import httpx
from app.core.config import settings
router = APIRouter(prefix="/amap", tags=["AMap Proxy"])
@router.get("/inputtips")
async def input_tips(
    keywords: str = Query(..., min_length=1),
    city: str = Query("", description="城市名称或 adcode"),
):
    """POI 联想输入 (InputTips) – relays to AMap v3 API."""
    params = {
        "key": settings.amap_key,
        "keywords": keywords,
        "city": city,
        "datatype": "all",
    }
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(
            "https://restapi.amap.com/v3/assistant/inputtips",
            params=params,
        )
        return resp.json()
