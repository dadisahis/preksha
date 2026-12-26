from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import httpx
import pytest

from app.api.financial import repository
from main import app


@pytest.fixture
def fake_repository():
    user = SimpleNamespace(
        id=UUID(int=1), display_name="Fixture", email="fixture@example.test",
        phone_number=None, country_code="IN", preferred_languages=["hi-IN", "en-IN"],
        created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc),
    )
    repo = SimpleNamespace(user=AsyncMock(return_value=user),
                           users=AsyncMock(return_value=[user]),
                           transactions=AsyncMock(return_value=[]),
                           account=AsyncMock(return_value=None))
    app.dependency_overrides[repository] = lambda: repo
    try:
        yield repo
    finally:
        app.dependency_overrides.pop(repository)


@pytest.mark.asyncio
async def test_user_list_and_profile(fake_repository):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/users")
        assert response.status_code == 200
        assert response.json()[0]["preferred_languages"] == ["hi-IN", "en-IN"]
        response = await client.get("/api/users/" + str(UUID(int=1)))
        assert response.status_code == 200
        assert response.json()["email"] == "fixture@example.test"


@pytest.mark.asyncio
async def test_missing_user_and_unowned_account_are_404(fake_repository):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        base = "/api/users/" + str(UUID(int=1))
        response = await client.get(base + "/transactions?account_id=" + str(UUID(int=2)))
        assert response.status_code == 404
        fake_repository.transactions.assert_not_awaited()
        fake_repository.user.return_value = None
        assert (await client.get(base)).status_code == 404


@pytest.mark.asyncio
async def test_list_query_validation(fake_repository):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        base = "/api/users/" + str(UUID(int=1))
        for query in ("limit=0", "offset=-1", "limit=1001", "start_date=2027-04-02&end_date=2027-04-01"):
            assert (await client.get(base + "/transactions?" + query)).status_code == 422
        fake_repository.transactions.assert_not_awaited()
        assert (await client.post("/api/users", json={})).status_code == 405
