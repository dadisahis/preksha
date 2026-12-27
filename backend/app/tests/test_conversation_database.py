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
from app.tests.test_conversation import turn, extraction
from app.providers.sarvam import StructuredResponseError
from app.services.conversation import ConversationService
from app.tools.visualization import RenderVisualizationTool
from app.tools.registry import ToolRegistry
from app.tools.report import ReportTool
from app.tools.breakdown import SpendingBreakdownTool
from app.tools.spending import SpendingSummaryTool
from app.tools.dates import ResolveDateRangeTool
from db import database_url, event_loop
from main import app
from scripts.seed_data import DATASET, seed

pytestmark = pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test",
                               reason="Explicitly select the migrated test database")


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
                        ToolRegistry([RenderVisualizationTool(), ReportTool(factory), SpendingBreakdownTool(factory),
                                      ResolveDateRangeTool(), SpendingSummaryTool(factory)]), factory)
                    app.dependency_overrides[conversation_service] = lambda: application
                    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                                 base_url="http://test") as client:
                        # The chart must survive a provider outage after the report query.
                        other_user = json.loads(DATASET.read_text())["users"][0]["id"]
                        gateway.complete_json.side_effect = [
                            *turn(dict(action="financial_report", dimension="category", date_mention=None)),
                            TimeoutError(),
                        ]
                        response = await client.post(f"/api/users/{other_user}/conversation-turns",
                            json={"text": "Show my spending by category", "reference_date":"2026-12-27"})
                        assert response.status_code == 200, response.text
                        body = response.json()
                        assert body["narration_status"] == "fallback"
                        assert "64%" in body["answer"]
                        assert body["confidence"]["level"] == "low"
                        assert body["confidence"]["score"] == 2
                        assert body["verification"]["steps"][1]["status"] == "limited"
                        assert 2 <= len(body["follow_ups"]) <= 3
                        assert [c["type"] for c in body["components"]] == ["bar"]
                        assert body["execution"]["metrics"]["total"]["value"] == 1250000
                        assert body["execution"]["datasets"]["breakdown"]["rows"] == [
                            {"label": "education", "value": 800000},
                            {"label": "discretionary", "value": 400000},
                            {"label": "loan_interest", "value": 50000},
                        ]
                        # Same user, different account selection must not reuse the original view.
                        account = json.loads(DATASET.read_text())["scenarios"]["bank_account_id"]
                        for selection, status in [([account], "clarification"), (None, "answered")]:
                            gateway.complete_json.side_effect = [
                                *turn(dict(action="change_visualization", display="pie"))]
                            response = await client.post(f"/api/users/{other_user}/conversation-turns",
                                json={"text": "Show that as a pie chart", "previous_result_id": body["id"],
                                      "account_ids": selection})
                            assert response.status_code == 200, response.text
                            updated = response.json()
                            assert updated["status"] == status
                            if selection:
                                assert not updated["execution"] and not updated["components"]
                            else:
                                assert updated["execution"] == body["execution"]
                                assert updated["components"][-1]["type"] == "pie"

                        for category, expected in (("groceries", 155000), ("food_delivery", 130000)):
                            gateway.complete_json.side_effect = [
                                *turn(dict(action="spending_summary", category=category, period="last_month", date_mention="last month",
                                     start_date=None, end_date=None, clarification_question=None)),
                                {"template": "Recorded spending was {net_spent} during {period}, from {gross_spent} less {refunds}."},
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": "Spending last month", "reference_date": "2026-04-01"})
                            assert response.status_code == 200, response.text
                            payload = response.json()
                            assert payload["spending"]["net_spent_paise"] == expected
                            assert payload["narration_status"] == "generated"
                            assert payload["spending"]["evidence"]

                        expected_total = -sum(row["amount_paise"] for row in fixture["ledger_entries"]
                                              if row["kind"] == "expense"
                                              and "2026-03-01" <= row["occurred_on"] <= "2026-03-31")
                        gateway.complete_json.side_effect = [
                            *turn(
                                dict(action="spending_summary", category=None, period="last_month", date_mention="pichle mahine",
                                     start_date=None, end_date=None, clarification_question=None), language="hi-IN", script_style="romanized"),
                            {"template": "{period} mein net kharcha {net_spent} tha. Purchases {gross_spent}, refunds {refunds}."},
                        ]
                        response = await client.post("/api/users/" + user_id + "/conversation-turns",
                            json={"text": "mere kharche kitne the pichle mahine?", "reference_date": "2026-04-01"})
                        assert response.status_code == 200, response.text
                        payload = response.json()
                        assert payload["spending"]["category"] is None
                        assert payload["spending"]["net_spent_paise"] == expected_total
                        assert payload["language"] == "hi-IN"
                        assert payload["spending"]["start_date"] == "2026-03-01"

                        # Named months must query their own rows even after a March answer.
                        for month, expected in ((1, 0), (2, 0), (3, 155000), (5, 0)):
                            gateway.complete_json.side_effect = [
                                *turn(dict(action="spending_summary", category="groceries", period="calendar_month",
                                     month=month, year=2026, date_mention=f"month {month}, 2026", clarification_question=None)),
                                {"template": "Recorded spending was {net_spent} during {period}, from {gross_spent} less {refunds}."},
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": f"Groceries in month {month}, 2026", "reference_date": "2026-12-26",
                                      "history": [{"role":"user","content":"Groceries in March 2026"}]})
                            assert response.status_code == 200, response.text
                            payload = response.json()
                            assert payload["spending"]["net_spent_paise"] == expected
                            assert payload["status"] == ("answered" if expected else "no_data")
                            assert payload["spending"]["start_date"] == f"2026-{month:02}-01"
                            assert payload["reference_date"] == "2026-12-26"

                        # A month with only a refund is excluded from activity, and
                        # a purchase fully refunded in the same month still counts.
                        from datetime import date
                        from uuid import uuid4
                        from app.models import LedgerEntry
                        bank = UUID(fixture["accounts"][0]["id"])
                        async with factory() as session, session.begin():
                            for month, amount in ((4,-200), (4,200), (5,300)):
                                session.add(LedgerEntry(id=uuid4(), account_id=bank, kind="expense",
                                    occurred_on=date(2026,month,1), amount_paise=amount, category="groceries"))
                        # The May refund changes the all-history total. Neither an omitted
                        # period nor stale annual bounds should leak it into March.
                        for dates in ({}, dict(period="custom", start_date="2026-01-01", end_date="2026-12-31")):
                            gateway.complete_json.side_effect = [
                                extraction(**dates) if dates else {},
                                *turn(dict(action="financial_report", dimension="category",
                                              date_mention="last month", period="last_month")),
                                TimeoutError(),
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": "Show my spending by category for the last month",
                                      "reference_date": "2026-04-01"})
                            assert response.status_code == 200, response.text
                            payload = response.json()
                            assert payload["report"]["total"] == expected_total
                            assert payload["confidence"]["score"] >= 3
                            assert payload["verification"]["steps"][0]["key"] == "resolve_date_range"
                            for bounds in (payload["scope"], payload["execution"]["context"]):
                                assert bounds["start_date"] == "2026-03-01"
                                assert bounds["end_date"] == "2026-03-31"

                        question = "In which months did I spend?"
                        previous = None
                        for expected_op in ("list_months", "highest_month"):
                            gateway.complete_json.side_effect = [
                                *turn(dict(action="spending_breakdown", operation="list_months", date_mention=None,
                                              display="bar", reuse_scope=False)),
                                {"answer":"Recorded spending: {result}"},
                            ]
                            response = await client.post("/api/users/" + user_id + "/conversation-turns",
                                json={"text": question, "previous_scope": previous, "reference_date":"2026-12-27"})
                            assert response.status_code == 200, response.text
                            body = response.json()
                            previous = body["scope"]
                            assert previous["operation"] == expected_op
                            rows = body["monthly"]["rows"]
                            assert rows[0]["net_paise"] == expected_total
                            assert [row["month"] for row in rows] == (
                                ["2026-03-01","2026-04-01"] if expected_op == "list_months" else ["2026-03-01"])
                            assert body["presentation"]["dataset"] == "months"
                            assert body["components"][0]["dataset_ref"] == "months"
                            assert body["components"][0]["type"] == body["presentation"]["type"]
                            question = "Which was highest?"

                        # Typed wording is an undated catalogue question even when
                        # the extractor emits stray date parameters without evidence.
                        url = f"/api/users/{user_id}/conversation-turns"
                        question = "Split spending by payment method"
                        gateway.complete_json.side_effect = [
                            extraction(date_mention=None, period="last_year", year=2025),
                            {"plan": {"action":"financial_report", "dimension":"payment_method"}},
                            TimeoutError(),
                        ]
                        typed = await client.post(url, json={"text":question, "reference_date":"2026-04-01"})
                        assert typed.status_code == 200, typed.text
                        body = typed.json()
                        assert body["status"] == "answered"
                        assert body["scope"]["start_date"] == "2026-01-01"
                        assert body["report"]["spec"]["dimension"] == "payment_channel"
                        assert body["report"]["total"] == expected_total
                        gateway.complete_json.reset_mock()
                        gateway.complete_json.side_effect = [TimeoutError()]
                        clicked = await client.post(url, json={
                            "text":question, "follow_up_key":"channels", "reference_date":"2026-04-01",
                            "previous_scope":{"operation":"monthly_totals", "category":"groceries",
                                              "start_date":"2026-03-01", "end_date":"2026-03-31"}})
                        assert clicked.status_code == 200, clicked.text
                        assert clicked.json()["report"]["total"] == 155000
                        assert clicked.json()["scope"]["start_date"] == "2026-03-01"
                        assert gateway.complete_json.await_count == 1
                        assert gateway.complete_json.await_args.args[1]["title"] == "InterpreterReply"

                        gateway.complete_json.side_effect = [
                            extraction(period="last_year"), extraction(period="last_year")]
                        ambiguous = await client.post(url, json={"text":"Show spending for that period"})
                        assert ambiguous.status_code == 200
                        assert ambiguous.json()["status"] == "clarification"
                        assert ambiguous.json()["execution"] is None
                        assert ambiguous.json()["answer"].endswith("?")

                        gateway.complete_json.side_effect = [
                            extraction(), {"plan":{"action":"respond","kind":"unsupported"}},
                            {"answer":"I cannot send payments."}]
                        unsupported = await client.post(url, json={"text":"Send a payment"})
                        assert unsupported.status_code == 200
                        assert unsupported.json()["status"] == "unsupported"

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
