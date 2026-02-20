from fastapi import APIRouter
from app.db.session import engine
from app.services.scheduler_service import run_scheduling_cycle

router = APIRouter(tags=["scheduler"])

@router.post("/scheduler/trigger")
async def trigger_scheduler() -> dict:
    async with engine.begin() as conn:
        result = await run_scheduling_cycle(conn)
    return result
