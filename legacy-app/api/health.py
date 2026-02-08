from datetime import datetime

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    return {"ok": True, "time": datetime.utcnow().isoformat() + "Z"}
