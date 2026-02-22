from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine
from app.core.config import settings
engine_options: dict = {
    "pool_pre_ping": True, 
    "pool_recycle": 1800, 
    "echo": False,
}
if not settings.database_url.startswith("sqlite"):
    engine_options.update(
        pool_size=50, 
        max_overflow=20, 
        pool_timeout=30
    )
engine = create_async_engine(settings.database_url, **engine_options)
async def get_db() -> AsyncGenerator[AsyncConnection, None]:
    async with engine.begin() as conn:
        yield conn
