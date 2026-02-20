from fastapi import APIRouter
from app.services.uav_scheduler import scheduler

router = APIRouter(tags=["scheduler"])

@router.post("/scheduler/trigger")
async def trigger_scheduler() -> dict:
    count = await scheduler.run_cycle()
    return {"status": "success", "dispatched_count": count or 0}
