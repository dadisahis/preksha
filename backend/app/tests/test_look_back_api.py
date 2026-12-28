"""HTTP contract and scoped PostgreSQL replay with rollback."""
import asyncio
import json
import os

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from db import database_url, event_loop, get_session
from main import app
from scripts.seed_data import DATASET, seed


@pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test", reason="Requires isolated PostgreSQL")
def test_look_back_http():
    async def check():
        engine = create_async_engine(database_url())
        data = json.loads(DATASET.with_name("spending_finances.json").read_bytes())
        uid, account = data["users"][0]["id"], data["accounts"][0]["id"]
        try:
            async with AsyncSession(engine) as session:
                await seed(session, DATASET.with_name("spending_finances.json"))
                async def scoped_session():
                    yield session
                app.dependency_overrides[get_session] = scoped_session
                try:
                    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                        body = dict(category="food_delivery", percentage=30, start_date="2026-03-01",
                                    end_date="2026-03-31", account_ids=[account], replay_account_id=account)
                        url = f"/api/users/{uid}/look-back"
                        res = await client.post(url, json=body)
                        assert res.status_code == 200, res.text
                        value = res.json()
                        assert value["reduction_paise"] == 39000
                        assert value["replay"]["scenario"]["days"][-1]["closing_balance_paise"] == 21856000
                        no_cash = await client.post(url, json={**body, "replay_account_id": None})
                        assert no_cash.json()["replay"] is None
                        for field, val in [("percentage", 101), ("end_date", "2026-02-01"),
                                           ("category", "rent"), ("account_ids", [account, account])]:
                            assert (await client.post(url, json={**body, field: val})).status_code == 422
                        invalid = {**body, "account_ids": ["00000000-0000-0000-0000-000000000001"],
                                   "replay_account_id": None}
                        assert (await client.post(url, json=invalid)).status_code == 404
                        missing = await client.post("/api/users/00000000-0000-0000-0000-000000000001/look-back", json=body)
                        assert missing.status_code == 404
                        assert not session.dirty
                finally:
                    app.dependency_overrides.pop(get_session, None)
                    await session.rollback()
        finally:
            await engine.dispose()
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
