from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

from app.core.config import settings

engine_options: dict = {"pool_pre_ping": True}
if not settings.database_url.startswith("sqlite"):
    engine_options.update(pool_size=20, max_overflow=10)
engine = create_async_engine(settings.database_url, **engine_options)


async def get_db() -> AsyncConnection:
    async with engine.begin() as conn:
        yield conn
