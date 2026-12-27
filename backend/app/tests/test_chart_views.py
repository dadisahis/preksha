from typing import get_args
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.schemas.conversation import ConversationRequest, PlanningDecision
from app.tests.test_conversation import service, stub_report
from app.tools.report import ReportResult, ReportSpec
from app.visualizations.registry import CATALOGUE, ComponentType
from scripts.generate_visualizations import outputs


def test_registry_contract():
    assert set(get_args(ComponentType)) == set(CATALOGUE)
    for file, generated in outputs().items():
        assert file.read_text(encoding="utf8") == generated
    with pytest.raises(ValidationError):
        PlanningDecision(action="change_visualization", display="pie", params={"show_legend": "false"})
    with pytest.raises(ValidationError):
        PlanningDecision(action="change_visualization", display="custom_js")


def report(values):
    return ReportResult(spec=ReportSpec(dimension="category"),
        rows=[dict(label=label, value=value) for label, value in zip(["food", "travel"], values)],
        total=sum(values), unit="INR_paise", first_record="2026-03-01", last_record="2026-03-15")


@pytest.mark.asyncio
async def test_reuses_only_owned_rows_without_more_queries_or_narration():
    change = {"action": "change_visualization", "display": "donut", "params": {"show_legend": False}}
    app, _, gateway = service([{"action": "financial_report", "date_mention": None, "dimension": "category", "display": "pie"},
        TimeoutError(), change, change, change])
    fetch = stub_report(app, report([100, 50]))
    first = await app.answer(UUID(int=1), ConversationRequest(text="Show a category pie chart"))
    assert first.components[-1].type == "pie"
    assert first.components[-1].params.show_legend
    request = ConversationRequest(text="इसे डोनट चार्ट में दिखाओ", previous_result_id=first.id)
    other = await app.answer(UUID(int=2), request)
    assert other.status == "clarification" and other.execution is None
    unknown = await app.answer(UUID(int=1), request.model_copy(update={"previous_result_id": UUID(int=3)}))
    assert unknown.status == "clarification"
    second = await app.answer(UUID(int=1), request)
    assert second.id != first.id and first.execution == second.execution
    assert second.components[-1].type == second.presentation.type == "donut"
    assert not second.components[-1].params.show_legend
    assert first.components[-1].type == "pie"
    assert first.confidence == second.confidence
    assert second.verification.steps[0].key == "view"
    assert first.verification.steps[0].key == "resolve_date_range"
    assert "previous_view" in gateway.complete_json.await_args.args[0][0]["content"]
    fetch.assert_awaited_once()
    assert gateway.complete_json.await_count == 9


@pytest.mark.asyncio
@pytest.mark.parametrize("values", [[100, -10], [0, 0]])
async def test_share_chart_does_not_mask_negative_values_or_zero_total(values):
    app, _, _ = service([{"action": "financial_report", "date_mention": None, "dimension": "category", "display": "pie"},
                         TimeoutError()])
    stub_report(app, report(values))
    response = await app.answer(UUID(int=1), ConversationRequest(text="Category pie chart"))
    assert response.components[-1].type == "table"
    assert "positive total" in response.answer
    assert [r.value for r in response.execution.datasets["breakdown"].rows] == values


@pytest.mark.asyncio
@pytest.mark.parametrize("text", ["give me pie chart?", "piechart?", "Iska pie chart dikhao", "इसे पाई चार्ट में दिखाओ"])
async def test_explicit_view_corrects_conflicting_plan_without_requery(text):
    wrong = {"action": "financial_report", "date_mention": None, "dimension": "category", "display": "bar"}
    app, _, gateway = service([wrong, TimeoutError(), wrong])
    fetch = stub_report(app, report([100, 50]))
    first = await app.answer(UUID(int=1), ConversationRequest(text="Show my spending by category"))
    changed = await app.answer(UUID(int=1), ConversationRequest(text=text,
        previous_result_id=first.id, previous_scope=first.scope))
    assert changed.presentation.type == changed.components[-1].type == "pie"
    assert changed.execution == first.execution
    assert first.presentation.type == "bar"
    fetch.assert_awaited_once()
    assert gateway.complete_json.await_count == 5


@pytest.mark.parametrize("text", ["Show last month's spending as a pie chart", "Don't use a pie chart",
    "Pie or bar?", "What is a pie chart?", "Make a pie chart for groceries", "Show that as a donut without a legend"])
def test_presentation_shortcut_requires_an_unambiguous_complete_command(text):
    from app.tools.visualization import display_command
    assert display_command(text) is None


@pytest.mark.asyncio
async def test_new_period_with_chart_still_queries_the_ledger():
    plan = {"action": "financial_report", "date_mention": None, "dimension": "category"}
    app, _, _ = service([plan, TimeoutError(),
        {**plan, "period": "last_month", "date_mention":"last month", "display": "pie"}, TimeoutError()])
    fetch = stub_report(app, report([100, 50]))
    first = await app.answer(UUID(int=1), ConversationRequest(text="Show my spending by category"))
    changed = await app.answer(UUID(int=1), ConversationRequest(text="Show last month's spending as a pie chart",
        reference_date="2026-04-01", previous_result_id=first.id, previous_scope=first.scope))
    assert fetch.await_count == 2
    assert fetch.await_args.args[0].start_date.isoformat() == "2026-03-01"
    assert changed.presentation.type == "pie"
