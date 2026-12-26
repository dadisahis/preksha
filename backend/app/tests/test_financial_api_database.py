"""HTTP-to-PostgreSQL coverage, enabled with PREKSHA_DB=preksha_test."""
import asyncio
import json
import os
from datetime import date
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.models import Account, LedgerEntry, User
from db import database_url, event_loop, get_session
from main import app
from scripts.seed_data import DATASET, seed

pytestmark = pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test",
                               reason="Explicitly select the migrated test database")


def test_read_endpoints_against_postgres():
    async def check():
        engine = create_async_engine(database_url())
        try:
            async with AsyncSession(engine) as session:
                try:
                    await seed(session)
                    fixture = json.loads(DATASET.read_text())
                    user_id = fixture["users"][0]["id"]
                    bank_id = fixture["scenarios"]["bank_account_id"]
                    foreign_user = User(id=uuid4(), display_name="Other fixture",
                                        email=str(uuid4()) + "@example.test", country_code="IN",
                                        preferred_languages=["en-IN"])
                    session.add(foreign_user)
                    await session.flush()
                    foreign_account = Account(id=uuid4(), user_id=foreign_user.id,
                                              name="Other account", kind="bank")
                    session.add(foreign_account)
                    await session.flush()

                    async def dependency():
                        yield session
                    app.dependency_overrides[get_session] = dependency
                    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                                 base_url="http://test") as client:
                        base = "/api/users/" + user_id
                        assert (await client.get(base)).json()["display_name"] == "Ramesh Sharma"
                        accounts = (await client.get(base + "/accounts?as_of=2026-04-01")).json()
                        assert len(accounts) == 2
                        bank = next(row for row in accounts if row["kind"] == "bank")
                        assert bank["latest_balance"]["balance_paise"] == 1100000
                        assert bank["latest_balance"]["as_of"] == "2026-03-31"
                        loan = next(row for row in accounts if row["kind"] == "loan")
                        assert loan["latest_balance"]["balance_paise"] == -9650000
                        earlier = (await client.get(base + "/accounts?as_of=2026-03-10")).json()
                        assert next(row for row in earlier if row["kind"] == "bank")["latest_balance"]["balance_paise"] == 1200000

                        balance_path = base + "/accounts/" + bank_id + "/balances"
                        assert len((await client.get(balance_path)).json()) == 2
                        transactions = (await client.get(base + "/transactions?account_id=" + bank_id)).json()
                        assert len(transactions) == 5
                        assert any(row["payment_channel"] == "upi" for row in transactions)
                        page = (await client.get(base + "/transactions?limit=1&offset=1")).json()
                        assert len(page) == 1
                        empty = (await client.get(base + "/transactions?start_date=2026-04-01")).json()
                        assert empty == []

                        planned_path = base + "/planned-cash-flows?start_date=2026-03-08&end_date=2026-03-08"
                        fee = (await client.get(planned_path + "&as_of=2026-03-10")).json()[0]
                        assert fee["remaining_amount_paise"] == 800000
                        assert fee["scheduled_date"] == "2026-03-08"
                        paid = (await client.get(planned_path + "&as_of=2026-03-16")).json()[0]
                        assert paid["settled_amount_paise"] == 800000
                        assert paid["remaining_amount_paise"] == 0

                        overview_response = await client.get(base + "/overview?as_of=2026-04-01")
                        assert overview_response.status_code == 200, overview_response.text
                        overview = overview_response.json()
                        assert overview["available_balance_paise"] == 1100000
                        assert overview["income_paise"] == 1500000
                        assert overview["spending_paise"] == 1250000
                        assert overview["cash_outflow_paise"] == 1600000
                        assert overview["net_cash_flow_paise"] == -100000
                        assert overview["upcoming_outflow_paise"] == 1600000
                        assert len(overview["upcoming"]) == 4

                        for path in (
                            "/accounts/" + str(foreign_account.id) + "/balances",
                            "/transactions?account_id=" + str(foreign_account.id),
                            "/planned-cash-flows?account_id=" + str(foreign_account.id),
                        ):
                            assert (await client.get(base + path)).status_code == 404
                        other = (await client.get("/api/users/" + str(foreign_user.id) + "/overview?as_of=2026-04-01")).json()
                        assert other["available_balance_paise"] is None
                        assert other["balance_data_complete"] is False
                        assert other["upcoming"] == []

                        session.add(LedgerEntry(
                            id=uuid4(), account_id=UUID(bank_id), occurred_on=date(2026, 3, 9),
                            amount_paise=-200000, kind="expense",
                            planned_cash_flow_id=UUID(fee["id"])))
                        await session.flush()
                        partial = (await client.get(planned_path + "&as_of=2026-03-10")).json()[0]
                        assert partial["remaining_amount_paise"] == 600000
                finally:
                    app.dependency_overrides.pop(get_session, None)
                    await session.rollback()
        finally:
            await engine.dispose()
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
