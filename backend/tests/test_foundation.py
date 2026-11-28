from httpx import ASGITransport, AsyncClient

from app.main import app


async def test_liveness_and_private_validation():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://localhost"
    ) as client:
        assert (await client.get("/health")).json() == {"status": "ok"}
        response = await client.post(
            "/api/v1/auth/login", json={"username": "alice", "password": "secret"}
        )
        assert response.status_code == 422
        assert "secret" not in response.text
