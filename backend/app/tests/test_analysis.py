"""Comparison windows, the three analyses and the corrected runway."""
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID

import pytest

from app.repositories.financial import FinancialRepository
from app.schemas.conversation import ConversationRequest
from app.schemas.investigation import InvestigationAction
from app.services.analysis import previous_window
from app.services.investigation import investigate
from app.tests.test_conversation import service, stub_report
from app.tests.test_upcoming_and_look_ahead import LANGUAGE, date_part
from app.tools.report import ReportResult


def report(measure, dimension, rows):
    return ReportResult(spec={"measure": measure, "dimension": dimension},
                        rows=[{"label": a, "value": b} for a, b in rows], total=sum(b for _, b in rows),
                        first_record=None, last_record=None, unit="INR_paise")


@pytest.mark.parametrize("start, end, period, count, expected", [
    ((2026, 12, 1), (2026, 12, 29), "this_month", None, ((2026, 11, 1), (2026, 11, 29))),
    ((2026, 2, 1), (2026, 2, 28), "last_month", None, ((2026, 1, 1), (2026, 1, 31))),
    ((2026, 10, 1), (2026, 11, 15), "this_quarter", None, ((2026, 7, 1), (2026, 8, 15))),
    ((2026, 9, 1), (2026, 11, 30), "last_n_months", 3, ((2026, 6, 1), (2026, 8, 31))),
])
def test_previous_window(start, end, period, count, expected):
    got = previous_window(date(*start), date(*end), period, count, "previous_period")
    assert got == tuple(date(*d) for d in expected)


async def ask(monkeypatch, kind, reports, principal=0):
    monkeypatch.setattr(FinancialRepository, "loan_principal_paid", AsyncMock(return_value=principal))
    application, _, _ = service([
        LANGUAGE, date_part("query"), {"plan": {"action": "financial_analysis", "analysis_kind": kind}},
        {"template": "no placeholders, so the computed fallback is used"}])
    stub_report(application, reports[0]).side_effect = reports
    return await application.answer(UUID(int=1), ConversationRequest(
        text="Analyse my money", reference_date="2026-12-29"))


@pytest.mark.asyncio
async def test_comparison_names_drivers(monkeypatch):
    result = await ask(monkeypatch, "period_comparison", [
        report("net_spending", "category", [("rent", 2000000), ("shopping", 900000)]),
        report("net_spending", "category", [("rent", 2000000), ("shopping", 400000)])])
    assert result.execution.metrics["change"].value == 500000
    assert "Shopping up ₹5,000" in result.answer
    assert "(20.8%)" in result.answer


@pytest.mark.asyncio
async def test_savings_rate(monkeypatch):
    result = await ask(monkeypatch, "savings_rate", [
        report("income", "total", [("Total", 10000000)]),
        report("net_spending", "total", [("Total", 7500000)])])
    assert result.execution.metrics["rate"].value == "25.0"


@pytest.mark.asyncio
async def test_fixed_versus_variable(monkeypatch):
    result = await ask(monkeypatch, "fixed_vs_variable", [
        report("net_spending", "category", [("rent", 3000000), ("dining_out", 1000000)])], principal=600000)
    metrics = result.execution.metrics
    assert (metrics["fixed"].value, metrics["variable"].value, metrics["principal"].value) == (
        3000000, 1000000, 600000)


@pytest.mark.parametrize("scheduled, need", [(0, 1300000), (2000000, 2000000)])
@pytest.mark.asyncio
async def test_runway_counts_principal_and_scheduled_floor(monkeypatch, scheduled, need):
    account = SimpleNamespace(id=UUID(int=9), kind="bank", currency_code="INR",
                              latest_balance=SimpleNamespace(balance_paise=5200000, as_of=date(2026, 12, 29)))
    monkeypatch.setattr(FinancialRepository, "accounts", AsyncMock(return_value=[account]))
    monkeypatch.setattr(FinancialRepository, "loan_principal_paid", AsyncMock(return_value=900000))
    monkeypatch.setattr(FinancialRepository, "planned_cash_flows", AsyncMock(return_value=[
        SimpleNamespace(direction="outflow", remaining_amount_paise=scheduled, account_id=UUID(int=9))]))
    months = report("net_spending", "month", [("2026-09", 1000000), ("2026-10", 1000000), ("2026-11", 1000000)])
    action = InvestigationAction.model_validate({"tasks": [
        {"id": "spend", "kind": "report", "question": "Monthly spending",
         "report": {"dimension": "month"}, "date_query": {"period": "last_n_months", "count": 3}},
        {"id": "cash", "kind": "cash_balance", "question": "Cash balance"},
        {"id": "runway", "kind": "runway", "question": "Cash runway",
         "spending_task_id": "spend", "cash_task_id": "cash"}]})
    session = MagicMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.__aexit__ = AsyncMock(return_value=None)
    outcome = await investigate(action, user_id=UUID(int=1), reference=date(2026, 12, 29), account_ids=None,
                                requested_dates=None, registry=SimpleNamespace(execute=AsyncMock(return_value=months)),
                                session_factory=MagicMock(return_value=session))
    assert outcome.execution.metrics["runway_monthly"].value == need
