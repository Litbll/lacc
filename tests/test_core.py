import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@pytest.mark.asyncio
async def test_list_products_public():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get("/api/v1/products/public")
    assert response.status_code == 200
    assert response.json()["ok"] is True
