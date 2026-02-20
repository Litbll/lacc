import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings

async def test_db():
    print(f"Testing connection to: {settings.database_url}")
    try:
        engine = create_async_engine(settings.database_url)
        async with engine.begin() as conn:
            print("Successfully connected to the database!")
            result = await conn.execute("SELECT 1")
            print(f"Query result: {result.scalar()}")
    except Exception as e:
        import traceback
        print(f"Connection failed: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_db())
