"""New chat routes with mocked model output and repository reads."""
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from app.repositories.financial import FinancialRepository
from app.schemas.conversation import ConversationRequest
from app.tests.test_conversation import extraction, service

LANGUAGE = {"language": "en-IN", "script_style": "native", "explicit_language": False}


def date_part(mode):
    part = extraction(mode=mode)
    return {k: v for k, v in part.items() if k not in LANGUAGE}


def flow(item_id, direction, paise, day, label):
    return SimpleNamespace(id=UUID(int=item_id), account_id=UUID(int=9), direction=direction,
                           remaining_amount_paise=paise, scheduled_date=date(2027, 4, day), description=label)


@pytest.mark.asyncio
async def test_upcoming_obligations(monkeypatch):
    planned = AsyncMock(return_value=[flow(1, "outflow", 1500000, 5, "Rent"),
                                      flow(2, "inflow", 5000000, 7, "Salary"),
                                      flow(3, "outflow", 0, 8, "Settled fee")])
    account = SimpleNamespace(id=UUID(int=9), kind="bank", currency_code="INR",
                              latest_balance=SimpleNamespace(balance_paise=1000000, as_of=date(2027, 4, 1)))
    monkeypatch.setattr(FinancialRepository, "planned_cash_flows", planned)
    monkeypatch.setattr(FinancialRepository, "accounts", AsyncMock(return_value=[account]))
    application, _, gateway = service([
        LANGUAGE, date_part("query"), {"plan": {"action": "upcoming_obligations"}},
        {"template": "{due}. {items}. {expected}. {left}."}])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="Which payments are coming up?", reference_date="2027-04-01"))
    assert result.status == "answered"
    assert result.execution.metrics["due"].value == 1500000
    assert result.execution.metrics["left"].value == -500000
    assert "Settled fee" not in result.answer
    assert planned.await_args.args[1].end_date == date(2027, 4, 30)
    planner_prompt = gateway.complete_json.await_args_list[2].args[0][0]["content"]
    assert '"mode": "query"' in planner_prompt


@pytest.mark.asyncio
async def test_future_what_if_hands_off_without_calculating():
    application, tool, _ = service([
        LANGUAGE, date_part("plan_future"),
        {"plan": {"action": "look_ahead", "what_if_kind": "income_delay", "delay_days": 10}},
        {"answer": "Nothing is calculated yet. Open Look Ahead to confirm your dates and amounts."}])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="What if my salary is ten days late?", reference_date="2027-04-01"))
    assert result.look_ahead_draft.kind == "income_delay"
    assert result.look_ahead_draft.delay_days == 10
    assert result.follow_ups[0].key == "explore_runway"
    assert result.execution is None and not tool.calls
