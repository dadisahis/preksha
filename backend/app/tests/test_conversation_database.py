"""Full HTTP/tool/database path with mocked model responses and rolled-back data."""
import asyncio
import json
import os

from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import httpx
import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.conversation import conversation_service
from app.providers.sarvam import StructuredResponseError
from app.services.conversation import ConversationService
from app.tools.registry import ToolRegistry
from app.tools.spending import SpendingSummaryTool
from app.tools.dates import ResolveDateRangeTool
from db import database_url, event_loop
from main import app
from scripts.seed_data import DATASET, seed

pytestmark = pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test",
                               reason="Explicitly select the migrated test database")


def envelope(plan):
    return dict(language='en-IN', script_style='native', plan=plan)


def test_conversation_http_tool_postgres():
    async def check():
        engine = create_async_engine(database_url())
        try:
            async with engine.connect() as connection:
                transaction = await connection.begin()
                factory = async_sessionmaker(connection, expire_on_commit=False,
                                             join_transaction_mode="create_savepoint")
                try:
                    fixture_path = DATASET.with_name("spending_finances.json")
                    fixture = json.loads(fixture_path.read_text())
                    user_id = fixture["users"][0]["id"]
                    async with factory() as session, session.begin():
                        await seed(session, fixture_path)
                        await seed(session)
                    gateway = SimpleNamespace(complete_json=AsyncMock())
                    application = ConversationService(gateway,
                        ToolRegistry([ResolveDateRangeTool(), SpendingSummaryTool(factory)]), factory)
                    app.dependency_overrides[conversation_service] = lambda: application
                    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                                 base_url="http://test") as client:
                        for category, expected in (("groceries", 155000), ("food_delivery", 130000)):
                            gateway.complete_json.side_effect = [
                                envelope(dict(action="spending_summary", category=category, period="last_month",
                                     start_date=None, end_date=None, clarification_question=None)),
                                {"template": "Recorded spending was {net_spent} during {period}, from {gross_spent} less {refunds}."},
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": "Spending last month", "reference_date": "2027-04-01"})
                            assert response.status_code == 200, response.text
                            payload = response.json()
                            assert payload["spending"]["net_spent_paise"] == expected
                            assert payload["narration_status"] == "generated"
                            assert payload["spending"]["evidence"]

                        expected_total = -sum(row["amount_paise"] for row in fixture["ledger_entries"]
                                              if row["kind"] == "expense"
                                              and "2027-03-01" <= row["occurred_on"] <= "2027-03-31")
                        gateway.complete_json.side_effect = [
                            {"language": "hi-IN", "script_style": "romanized", "plan":
                                dict(action="spending_summary", category=None, period="last_month",
                                     start_date=None, end_date=None, clarification_question=None)},
                            {"template": "{period} mein net kharcha {net_spent} tha. Purchases {gross_spent}, refunds {refunds}."},
                        ]
                        response = await client.post("/api/users/" + user_id + "/conversation-turns",
                            json={"text": "mere kharche kitne the pichle mahine?", "reference_date": "2027-04-01"})
                        assert response.status_code == 200, response.text
                        payload = response.json()
                        assert payload["spending"]["category"] is None
                        assert payload["spending"]["net_spent_paise"] == expected_total
                        assert payload["language"] == "hi-IN"
                        assert payload["spending"]["start_date"] == "2027-03-01"

                        # Named months must query their own rows even after a March answer.
                        for month, expected in ((1, 0), (2, 0), (3, 155000), (5, 0)):
                            gateway.complete_json.side_effect = [
                                envelope(dict(action="spending_summary", category="groceries", period="calendar_month",
                                     month=month, year=2027, clarification_question=None)),
                                {"template": "Recorded spending was {net_spent} during {period}, from {gross_spent} less {refunds}."},
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": f"Groceries in month {month}, 2027", "reference_date": "2026-12-26",
                                      "history": [{"role":"user","content":"Groceries in March 2027"}]})
                            assert response.status_code == 200, response.text
                            payload = response.json()
                            assert payload["spending"]["net_spent_paise"] == expected
                            assert payload["spending"]["start_date"] == f"2027-{month:02}-01"
                            assert payload["reference_date"] == "2026-12-26"

                        gateway.complete_json.side_effect = StructuredResponseError("malformed provider output")
                        response = await client.post("/api/users/" + user_id + "/conversation-turns",
                            json={"text": "What can you do?"})
                        assert response.status_code == 502
                        assert "Please try again" in response.json()["detail"]

                        gateway.complete_json.reset_mock()
                        foreign = json.loads(DATASET.read_text())["scenarios"]["bank_account_id"]
                        response = await client.post("/api/users/" + user_id + "/conversation-turns",
                            json={"text": "Groceries", "account_ids": [foreign]})
                        assert response.status_code == 404
                        gateway.complete_json.assert_not_awaited()
                finally:
                    app.dependency_overrides.pop(conversation_service, None)
                    await transaction.rollback()
        finally:
            await engine.dispose()
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
