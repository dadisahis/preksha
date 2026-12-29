from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID

import httpx
import pytest
from pydantic import ValidationError

from app.api.conversation import conversation_service
from app.schemas.conversation import ConversationRequest, SpendingPlan
from app.schemas.spending import SpendingSummary, SpendingSummaryRequest
from app.services.conversation import ConversationService, render_narration
from app.dates import DateQuery, resolve_period
from app.tools.dates import ResolveDateRangeTool
from app.tools.visualization import RenderVisualizationTool
from app.tools.registry import ToolContext, ToolRegistry
from app.tools.report import ReportResult, ReportRow, ReportSpec
from main import app

ACTION = dict(action="spending_summary", category="groceries", period="last_month",
            start_date=None, end_date=None, clarification_question=None)
TEMPLATE = "Recorded grocery spending was {net_spent} during {period}, from {gross_spent} in purchases less {refunds} in refunds."


def summary():
    return SpendingSummary(
        user_id=UUID(int=1), category="groceries", resolved_categories=["groceries"],
        account_ids=[UUID(int=2)], start_date="2027-03-01", end_date="2027-03-31",
        currency_code="INR", gross_spent_paise=170000, refunds_paise=15000,
        net_spent_paise=155000, transaction_count=3, evidence=[], evidence_truncated=True)


class RecordingTool:
    name = "spending_summary"
    description = "Fixture tool"
    input_schema = SpendingSummaryRequest

    def __init__(self):
        self.calls = []

    async def execute(self, arguments, context):
        self.calls.append((arguments, context))
        return summary()


def stub_report(application, result):
    from app.tools.report import ReportTool
    tool = ReportTool(None)
    tool.execute = AsyncMock(return_value=result)
    application.registry.tools[tool.name] = tool
    return tool.execute


PLAN = {**ACTION, "date_mention": "last month"}


def extraction(**overrides):
    return {"language": "en-IN", "script_style": "native", "explicit_language": False,
            "date_mention": None, "requires_date_clarification": False, **overrides}


def turn(plan, language="en-IN", script_style="native"):
    """Build separate provider responses from a compact test fixture."""
    dates = {"date_mention", *DateQuery.model_fields}
    date_part = extraction(**{k: v for k, v in plan.items() if k in dates})
    for key in ("language", "script_style", "explicit_language"):
        date_part.pop(key)
    return [
        {"language": language, "script_style": script_style,
         "explicit_language": plan.get("explicit_language", False)},
        date_part,
        {"plan": {k: v for k, v in plan.items() if k not in dates}},
    ]


def service(responses):
    calls = []
    for item in responses:
        if isinstance(item, dict) and "action" in item:
            calls.extend(turn(item))
        elif isinstance(item, dict) and "plan" in item and "language" in item:
            calls.extend(turn(**item))
        else:
            calls.append(item)
    gateway = SimpleNamespace(complete_json=AsyncMock(side_effect=calls))
    span = MagicMock()
    span.one.return_value = (date(2025, 1, 1), date(2027, 12, 31))
    session = SimpleNamespace(get=AsyncMock(return_value=object()), execute=AsyncMock(return_value=span))
    manager = MagicMock()
    manager.__aenter__ = AsyncMock(return_value=session)
    manager.__aexit__ = AsyncMock(return_value=None)
    factory = MagicMock(return_value=manager)
    tool = RecordingTool()
    return ConversationService(gateway, ToolRegistry([ResolveDateRangeTool(), tool, RenderVisualizationTool()]), factory), tool, gateway


@pytest.mark.asyncio
async def test_interpret_execute_narrate():
    application, tool, gateway = service([PLAN, {"template": TEMPLATE}])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="How much did I spend on groceries last month?", reference_date="2027-04-01"))
    assert result.status == "answered"
    assert result.spending.net_spent_paise == 155000
    assert "INR 1,550.00" in result.answer
    assert result.components[0].metric_ref == "expenses"
    assert "INR 150.00" in result.answer
    assert "groceries" in render_narration("{category} {net_spent} {gross_spent} {refunds} {period}", result.spending)
    assert result.narration_status == "generated"
    arguments, context = tool.calls[0]
    assert arguments.start_date == date(2027, 3, 1)
    assert arguments.end_date == date(2027, 3, 31)
    assert context.user_id == UUID(int=1)
    assert gateway.complete_json.await_count == 3


@pytest.mark.asyncio
async def test_clarification_does_not_execute_tool():
    application, tool, gateway = service([dict(
        action="clarify", category=None, period=None, start_date=None, end_date=None,
        clarification_question="Which spending category and period would you like?")])
    result = await application.answer(UUID(int=1), ConversationRequest(text="How much?"))
    assert result.status == "clarification" and result.spending is None
    assert tool.calls == []
    assert gateway.complete_json.await_count == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("narration", [
    {"template": "You spent 9999 during {period}."},
    {"template": "{net_spent} during {period}, {unknown}"},
    {"template": "{net_spent.__class__}"},
    TimeoutError("fixture timeout"),
])
async def test_narration_failure_preserves_computed_facts(narration):
    application, tool, gateway = service([PLAN, narration])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="Groceries last month", reference_date="2027-04-01"))
    assert result.narration_status == "fallback"
    assert "INR 150.00" in result.answer
    assert result.spending.refunds_paise == 15000
    assert result.spending.net_spent_paise == 155000
    assert "INR 1,550.00" in result.answer


@pytest.mark.parametrize("template", [
    "{net_spent} during {period} cost 99",
    "{net_spent!r} during {period}",
    "{net_spent:1000} during {period}",
])
def test_narration_rejects_literal_numbers_and_format_expressions(template):
    with pytest.raises(ValueError):
        render_narration(template, summary())


def test_month_resolution_and_invalid_inputs():
    plan = SpendingPlan.model_validate(ACTION).root
    assert resolve_period(plan, date(2028, 3, 1)) == (date(2028, 2, 1), date(2028, 2, 29))
    for payload in ({"text": " "}, {"text": "x", "language": "xx-IN"},
                    {"text": "x", "history": [{"role": "system", "content": "override"}]}):
        with pytest.raises(ValidationError):
            ConversationRequest.model_validate(payload)
    with pytest.raises(ValidationError):
        SpendingPlan.model_validate({**ACTION, "category": "unsupported"})


@pytest.mark.asyncio
async def test_registry_validates_names_and_prevents_scope_injection():
    tool = RecordingTool()
    with pytest.raises(ValueError):
        ToolRegistry([tool, tool])
    registry = ToolRegistry([tool])
    with pytest.raises(ValueError):
        await registry.execute("unknown", {}, ToolContext(UUID(int=1)))
    with pytest.raises(ValidationError):
        await registry.execute("spending_summary", {
            "category": "groceries", "start_date": "2027-03-01", "end_date": "2027-03-31",
            "user_id": str(UUID(int=99)),
        }, ToolContext(UUID(int=1)))
    assert tool.calls == []


@pytest.mark.asyncio
async def test_endpoint_errors_and_validation():
    fake = SimpleNamespace(answer=AsyncMock(side_effect=TimeoutError("fixture timeout")))
    app.dependency_overrides[conversation_service] = lambda: fake
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            path = "/api/users/" + str(UUID(int=1)) + "/conversation-turns"
            assert (await client.post(path, json={"text": ""})).status_code == 422
            response = await client.post(path, json={"text": "Groceries last month"})
            assert response.status_code == 504
            assert "fixture timeout" not in response.text
            from sarvamai.core import ApiError
            for error, expected in [
                (httpx.ConnectError("private"), 503), (ApiError(status_code=429, body="private"), 503),
                (ApiError(status_code=503, body="private"), 503), (ApiError(status_code=504, body="private"), 504),
            ]:
                fake.answer.side_effect = error
                response = await client.post(path, json={"text": "Show income"})
                assert response.status_code == expected
                assert "private" not in response.text
    finally:
        app.dependency_overrides.pop(conversation_service)


@pytest.mark.parametrize("language", [
    "en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN",
    "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
])
def test_conversation_accepts_supported_languages(language):
    assert ConversationRequest(text="Spending", language=language).language == language

def test_escaped_known_placeholders_are_grounded_and_unknown_ones_fail():
    text = render_narration(
        "Your {{category}} spending over {period} is {net_spent}. "
        "Gross {gross_spent}, refunds {refunds}.", summary())
    assert "groceries" in text
    assert "INR 1,550.00" in text
    assert "{" not in text
    with pytest.raises(ValueError):
        render_narration("{net_spent} {period} {gross_spent} {refunds} {{unknown}}", summary())


@pytest.mark.asyncio
async def test_unconfigured_provider_returns_503(monkeypatch):
    monkeypatch.setattr(app.state, "sarvam", None, raising=False)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/users/" + str(UUID(int=1)) + "/conversation-turns",
            json={"text": "Groceries last month"})
        assert response.status_code == 503

@pytest.mark.parametrize("month,year,reference,start,end", [
    (1, 2027, date(2027, 4, 1), date(2027, 1, 1), date(2027, 1, 31)),
    (2, 2028, date(2028, 4, 1), date(2028, 2, 1), date(2028, 2, 29)),
    (3, 2027, date(2026, 12, 26), date(2027, 3, 1), date(2027, 3, 31)),
    (12, None, date(2027, 1, 15), date(2026, 12, 1), date(2026, 12, 31)),
])
def test_named_months_are_resolved_independently(month,year,reference,start,end):
    plan = SpendingPlan.model_validate(dict(
        action="spending_summary", category="groceries", period="calendar_month",
        month=month, year=year, clarification_question=None)).root
    assert resolve_period(plan, reference) == (start,end)


def test_default_reference_date_is_today_in_india():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    expected = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    assert ConversationRequest(text="Groceries last month").reference_date == expected


@pytest.mark.asyncio
async def test_new_month_is_not_replaced_by_previous_history():
    plan = dict(action="spending_summary", category="groceries", period="calendar_month",
                month=1, year=2027, date_mention="January 2027", clarification_question=None)
    application, tool, gateway = service([plan, {"template": TEMPLATE}])
    await application.answer(UUID(int=1), ConversationRequest(
        text="And January 2027?", reference_date="2027-04-01",
        history=[{"role":"user","content":"Groceries in March 2027"},
                 {"role":"assistant","content":"Recorded grocery spending for March was INR 1550."}]))
    assert tool.calls[0][0].start_date == date(2027,1,1)
    assert tool.calls[0][0].end_date == date(2027,1,31)
@pytest.mark.asyncio
async def test_capabilities_are_a_direct_reply_without_spending():
    envelope = {"language": "en-IN", "script_style": "native", "plan": {
        "action": "respond", "kind": "capabilities",
        "answer": "I can explain financial concepts and help you review recorded spending."}}
    application, tool, gateway = service([envelope, {"answer": "I can summarize monthly spending."}])
    result = await application.answer(UUID(int=1), ConversationRequest(text="What can you do?"))
    assert result.status == "answered"
    assert result.spending is None
    assert result.answer == "I can summarize monthly spending."
    assert tool.calls == []
    assert gateway.complete_json.await_count == 3


@pytest.mark.asyncio
async def test_auto_language_follows_malayalam_over_english_preference():
    native_answer = "\u0d0e\u0d28\u0d3f\u0d15\u0d4d\u0d15\u0d4d \u0d28\u0d3f\u0d19\u0d4d\u0d19\u0d33\u0d41\u0d1f\u0d46 \u0d1a\u0d46\u0d32\u0d35\u0d41\u0d15\u0d33\u0d4d\u200d \u0d2a\u0d30\u0d3f\u0d36\u0d47\u0d3e\u0d27\u0d3f\u0d15\u0d4d\u0d15\u0d3e\u0d28\u0d4d\u200d \u0d38\u0d39\u0d3e\u0d2f\u0d3f\u0d15\u0d4d\u0d15\u0d3e\u0d02."
    application, tool, gateway = service([{
        "language": "ml-IN", "script_style": "native",
        "plan": {"action": "respond", "kind": "capabilities", "answer": native_answer}}, {"answer":native_answer}])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="\u0d28\u0d3f\u0d28\u0d15\u0d4d\u0d15\u0d4d \u0d0e\u0d28\u0d4d\u0d24\u0d4a\u0d15\u0d4d\u0d15\u0d46 \u0d1a\u0d46\u0d2f\u0d4d\u0d2f\u0d3e\u0d28\u0d4d\u200d \u0d15\u0d34\u0d3f\u0d2f\u0d41\u0d02?",
        language="en-IN", language_mode="auto"))
    assert result.language == "ml-IN"
    assert result.answer == native_answer
    assert tool.calls == []
    prompt = gateway.complete_json.await_args_list[0].args[0][0]["content"]
    assert "language_preference" not in prompt


@pytest.mark.asyncio
async def test_spending_narration_uses_interpreted_language_and_native_fallback():
    application, tool, gateway = service([
        {"language": "ml-IN", "script_style": "native", "plan": PLAN},
        TimeoutError("fixture timeout"),
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="Groceries last month", reference_date="2027-04-01", language="en-IN"))
    assert result.language == "ml-IN"
    assert result.spending.net_spent_paise == 155000
    assert result.narration_status == "fallback"
    assert any("\u0d00" <= character <= "\u0d7f" for character in result.answer)
    assert "INR 1,550.00" in result.answer
    assert gateway.complete_json.await_args.kwargs["task"] == "narration"
    narration_messages = gateway.complete_json.await_args.args[0]
    assert '"language": "ml-IN"' in narration_messages[0]["content"]


@pytest.mark.parametrize("language", [
    "en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN",
    "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN",
])
def test_localized_fallbacks_preserve_all_computed_values(language):
    from app.prompts import fallback_narration
    result = render_narration(fallback_narration(language, "native"), summary())
    assert "INR 1,550.00" in result
    assert "INR 1,700.00" in result
    assert "INR 150.00" in result
    assert "{" not in result


@pytest.mark.asyncio
async def test_english_narration_cannot_override_native_response_language():
    application, tool, gateway = service([
        {"language": "ml-IN", "script_style": "native", "plan": PLAN},
        {"template": TEMPLATE},
        {"template": TEMPLATE},  # the corrective retry is also English
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(text="Groceries last month"))
    assert result.language == "ml-IN"
    assert result.narration_status == "fallback"
    assert any(0x0D00 <= ord(char) <= 0x0D7F for char in result.answer)
    assert result.spending.net_spent_paise == 155000


@pytest.mark.parametrize("values", [
    {"action": "respond", "kind": "invalid"},
    {"action": "spending_summary", "category": "groceries", "period": "custom"},
    {"action": "spending_summary", "category": "groceries", "period": "custom",
     "start_date": "2027-03-31", "end_date": "2027-03-01"},
])
def test_provider_plan_is_validated_before_execution(values):
    from app.schemas.conversation import PlanningDecision

    with pytest.raises(ValidationError):
        PlanningDecision.model_validate(values).to_action()


def test_direct_reply_never_executes_incidental_financial_fields():
    from app.schemas.conversation import PlanningDecision

    action = PlanningDecision(
        action="respond", kind="capabilities", answer="I can summarize recorded spending.",
        category="groceries",
    ).to_action()
    assert action.action == "respond"
    assert "category" not in action.model_dump()


@pytest.mark.asyncio
async def test_hinglish_total_spending_executes_without_category():
    application, tool, gateway = service([
        {"language": "hi-IN", "script_style": "romanized", "plan": {**PLAN, "category": None, "date_mention":"pichle mahine"}},
        {"template": "{period} mein aapka net kharcha {net_spent} tha. Purchases {gross_spent} aur refunds {refunds} the."},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="mere kharche kitne the pichle mahine?", reference_date="2027-04-01"))
    assert result.status == "answered"
    assert result.language == "hi-IN"
    arguments, context = tool.calls[0]
    assert arguments.category is None
    assert arguments.start_date == date(2027, 3, 1)
    assert arguments.end_date == date(2027, 3, 31)


@pytest.mark.asyncio
@pytest.mark.parametrize("period,start,end", [
    ("last_month", date(2027, 3, 1), date(2027, 3, 31)),
    ("this_month", date(2027, 4, 1), date(2027, 4, 15)),
])
async def test_relative_period_ignores_model_supplied_dates(period, start, end):
    application, tool, gateway = service([
        {**PLAN, "category": None, "period": period, "date_mention": period.replace("_", " "),
         "start_date": "2026-12-31", "end_date": "2026-12-01"},
        {"template": TEMPLATE},
    ])
    await application.answer(UUID(int=1), ConversationRequest(
        text="Total spending " + period.replace("_", " "), reference_date="2027-04-15"))
    arguments, context = tool.calls[0]
    assert arguments.start_date == start
    assert arguments.end_date == end
    assert arguments.category is None
    assert gateway.complete_json.await_count == 3


@pytest.mark.asyncio
async def test_malformed_interpretation_has_one_repair_before_one_tool_execution():
    from app.providers.sarvam import StructuredResponseError

    application, tool, gateway = service([
        StructuredResponseError("Sarvam returned malformed structured content"),
        {**PLAN, "category": None, "date_mention":"pichle mahine"},
        {"template": TEMPLATE},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="mere kharche kitne the pichle mahine?", reference_date="2027-04-01"))
    assert result.status == "answered"
    assert len(tool.calls) == 1
    assert gateway.complete_json.await_count == 4
    repair_messages = gateway.complete_json.await_args_list[1].args[0]
    assert repair_messages[-1]["role"] == "system"
    assert "previous interpretation" in repair_messages[-1]["content"]


@pytest.mark.asyncio
async def test_invalid_plan_repaired_without_executing_invalid_arguments():
    application, tool, gateway = service([
        *turn({**PLAN, "category": "unknown"}),
        turn(PLAN)[1],
        {"template": TEMPLATE},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(text="Groceries last month"))
    assert result.status == "answered"
    assert len(tool.calls) == 1
    assert tool.calls[0][0].category.value == "groceries"
    assert gateway.complete_json.await_count == 4


@pytest.mark.asyncio
async def test_repair_is_bounded_and_never_runs_tool_on_failure():
    from app.providers.sarvam import StructuredResponseError

    application, tool, gateway = service([
        StructuredResponseError("Sarvam returned malformed structured content"),
        StructuredResponseError("Sarvam returned malformed structured content"),
    ])
    with pytest.raises(StructuredResponseError):
        await application.answer(UUID(int=1), ConversationRequest(text="Spending last month"))
    assert gateway.complete_json.await_count == 2
    assert tool.calls == []


@pytest.mark.asyncio
async def test_timeout_does_not_trigger_interpretation_repair():
    application, tool, gateway = service([TimeoutError("timeout")])
    with pytest.raises(TimeoutError):
        await application.answer(UUID(int=1), ConversationRequest(text="Spending last month"))
    assert gateway.complete_json.await_count == 1
    assert tool.calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize("values,start,end", [
    ({"date_mention":"April this year", "period":"calendar_month", "month":4, "year_reference":"this_year", "year":2025},
     date(2026,4,1), date(2026,4,30)),
    ({"date_mention":"March this year", "period":"calendar_month", "month":3, "year_reference":"this_year", "year":2025},
     date(2026,3,1), date(2026,3,31)),
    ({"date_mention":"this quarter","period":"this_quarter"}, date(2026,10,1), date(2026,12,26)),
    ({"date_mention":"last quarter","period":"last_quarter"}, date(2026,7,1), date(2026,9,30)),
    ({"date_mention":"last year","period":"last_year"}, date(2025,1,1), date(2025,12,31)),
])
async def test_conversation_uses_central_date_labels(values, start, end):
    application, tool, gateway = service([
        {**PLAN, **values, "category":None}, {"template":TEMPLATE},
    ])
    await application.answer(UUID(int=1), ConversationRequest(
        text="Spending for " + values["date_mention"], reference_date="2026-12-26"))
    arguments, context = tool.calls[0]
    assert (arguments.start_date, arguments.end_date) == (start, end)


@pytest.mark.asyncio
async def test_date_tool_precedes_spending_and_its_result_drives_query():
    application, tool, gateway = service([
        {**PLAN, "period":"last_quarter", "date_mention":"last quarter", "category":None}, {"template":TEMPLATE},
    ])
    execute = application.registry.execute
    application.registry.execute = AsyncMock(side_effect=execute)
    await application.answer(UUID(int=1), ConversationRequest(
        text="Total spending last quarter", reference_date="2026-12-26"))
    calls = application.registry.execute.await_args_list
    assert [call.args[0] for call in calls] == ["resolve_date_range", "spending_summary"]
    assert calls[0].args[2].reference_date == date(2026, 12, 26)
    assert calls[1].args[1]["start_date"] == "2026-07-01"
    assert calls[1].args[1]["end_date"] == "2026-09-30"


@pytest.mark.asyncio
async def test_date_tool_failure_prevents_financial_query():
    application, tool, gateway = service([PLAN])
    application.registry.execute = AsyncMock(side_effect=ValueError("Invalid date range"))
    with pytest.raises(ValueError, match="Invalid date range"):
        await application.answer(UUID(int=1), ConversationRequest(text="Groceries last month"))
    assert tool.calls == []
    assert application.registry.execute.await_count == 1
    assert application.registry.execute.await_args.args[0] == "resolve_date_range"
    assert gateway.complete_json.await_count == 2


@pytest.mark.asyncio
async def test_direct_reply_skips_date_and_spending_tools():
    application, tool, gateway = service([
        {"action":"respond", "kind":"greeting", "answer":"Hello!"}, {"answer":"Hello!"},
    ])
    application.registry.execute = AsyncMock()
    result = await application.answer(UUID(int=1), ConversationRequest(text="Hello"))
    assert result.answer == "Hello!"
    application.registry.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_narration_selects_only_available_kpis():
    application, tool, gateway = service([PLAN, {
        "template":TEMPLATE,
        "components":[{"type":"kpi_card","metric_ref":"expenses","label":"Net spending"},
                      {"type":"kpi_card","metric_ref":"made_up_balance"}],
    }])
    result = await application.answer(UUID(int=1),ConversationRequest(text="Groceries last month"))
    assert result.execution.metrics["expenses"].value == 155000
    assert len(result.components) == 1
    assert result.components[0].metric_ref == "expenses"


@pytest.mark.asyncio
@pytest.mark.parametrize("reply", [
    TimeoutError(),
    {"answer": "You spent INR 999.", "components": []},
    {"answer": "{result}", "components": [{"type": "bar", "dataset_ref": "invented"}]},
    {"answer": "{result}", "components": [{"type": "kpi_card", "metric_ref": "total"}]},
    {"answer": "Your recorded net spending was {total}. {top_group} was the largest category at {top_value}.",
     "components": [{"type": "kpi_card", "metric_ref": "total"},
                    {"type": "bar", "metric_ref": "breakdown", "dataset_ref": "breakdown"}]},
])
async def test_category_report_always_returns_grounded_takeaway_and_chart(reply):
    application, _, gateway = service([{"action": "financial_report", "date_mention": None, "dimension": "category"}, reply])
    stub_report(application, ReportResult(
        spec=ReportSpec(dimension="category"),
        rows=[ReportRow(label="education", value=800000),
              ReportRow(label="discretionary", value=400000),
              ReportRow(label="loan_interest", value=50000)],
        total=1250000, first_record="2026-03-03", last_record="2026-03-16", unit="INR_paise"))
    result = await application.answer(UUID(int=1), ConversationRequest(text="Show my spending by category"))
    assert [(c.type, c.metric_ref, c.dataset_ref) for c in result.components] == [
        ("bar", None, "breakdown")]
    assert result.presentation.type == "bar"
    assert result.narration_status == ("generated" if isinstance(reply, dict) and "{total}" in reply["answer"]
                                       else "fallback")
    assert result.execution.metrics["total"].value == sum(
        row.value for row in result.execution.datasets["breakdown"].rows)
    assert "12,500" in result.answer and "8,000" in result.answer and "Education" in result.answer
    assert "999" not in result.answer and "discretionary:" not in result.answer
    assert gateway.complete_json.await_count == 3
    assert gateway.complete_json.await_args.kwargs["task"] == "narration"
    narration_messages = gateway.complete_json.await_args.args[0]
    assert all("1250000" not in msg["content"] and "800000" not in msg["content"]
               for msg in narration_messages)


@pytest.mark.asyncio
async def test_report_respects_table_and_keeps_valid_labels_and_count_units():
    application, _, gateway = service([
        {"action": "financial_report", "date_mention": None, "dimension": "payment_channel", "ordering": "value_asc",
         "measure": "purchase_count", "display": "table"},
        {"answer": "Of {total} purchases, {top_group} accounted for {top_value}.", "components": [
            {"type": "mistake"}, {"type": "bar", "dataset_ref": "breakdown"},
            {"type": "table", "dataset_ref": "breakdown", "label": "Purchases by payment method"}]},
    ])
    stub_report(application, ReportResult(
        spec=ReportSpec(dimension="payment_channel", measure="purchase_count", ordering="value_asc"),
        rows=[ReportRow(label="cash", value=1), ReportRow(label="UPI", value=3)],
        total=4, first_record="2026-03-03", last_record="2026-03-16", unit="count"))
    result = await application.answer(UUID(int=1), ConversationRequest(text="Purchase counts by channel as a table"))
    assert result.narration_status == "generated"
    assert "UPI" in result.answer and "3 (75%)" in result.answer and "₹" not in result.answer
    assert [c.type for c in result.components] == ["table"]
    assert result.components[0].label == "Purchases by payment method"
    assert "required_placeholders" in gateway.complete_json.await_args.args[0][0]["content"]


@pytest.mark.asyncio
async def test_no_chart_or_zero_card_for_empty_report():
    application, _, _ = service([{"action": "financial_report", "date_mention": None, "dimension": "category"},
        {"answer": "No matching recorded expenses.", "components": [{"type": "kpi_card", "metric_ref": "total"}]}])
    stub_report(application, ReportResult(spec=ReportSpec(dimension="category"),
        rows=[], total=0, first_record=None, last_record=None, unit="INR_paise"))
    result = await application.answer(UUID(int=1), ConversationRequest(text="Show my spending by category"))
    assert result.components == [] and result.presentation is None
    assert result.status == "no_data"
    assert result.confidence.level == "insufficient"
    assert result.confidence.score == 0
    assert result.verification.steps[-1].status == "limited"
    assert result.narration_status == "generated"


@pytest.mark.parametrize("values,expected", [
    ([100, 100], {"total": "₹2"}),
    ([100, -50], {"total": "₹0.50", "top_group": "Food", "top_value": "₹1"}),
    ([-100], {"total": "₹-1"}),
])
def test_takeaway_avoids_false_ranks_and_misleading_shares(values, expected):
    from app.services.conversation import report_fields
    report = ReportResult(spec=ReportSpec(dimension="category"),
        rows=[ReportRow(label=label, value=value) for label, value in zip(["food", "travel"], values)],
        total=sum(values), first_record="2026-03-03", last_record="2026-03-16", unit="INR_paise")
    assert report_fields(report) == expected


@pytest.mark.asyncio
@pytest.mark.parametrize("phrase, fields, expected", [
    ("", {}, ("2026-01-01", "2026-12-27")),
    ("on 12 Feb 2025", dict(period="custom", start_date="2025-02-12", end_date="2025-02-12"),
     ("2025-02-12", "2025-02-12")),
    ("from 28 Dec 2025 to 2 Jan 2026", dict(period="custom", start_date="2025-12-28", end_date="2026-01-02"),
     ("2025-12-28", "2026-01-02")),
    ("pichle 7 din", dict(period="last_n_days", count=7), ("2026-12-21", "2026-12-27")),
    ("last financial year", dict(period="last_financial_year"), ("2025-04-01", "2026-03-31")),
])
async def test_spending_window_from_latest_question(phrase, fields, expected):
    application, tool, _ = service([
        dict(action="spending_summary", date_mention=phrase or None, reuse_scope=bool(phrase), **fields),
        TimeoutError(),
    ])
    await application.answer(UUID(int=1), ConversationRequest(
        text="Show my spending " + phrase, reference_date="2026-12-27",
        previous_scope=dict(operation="monthly_totals", start_date="2025-01-01", end_date="2025-01-31")))
    args, _ = tool.calls[0]
    assert (args.start_date.isoformat(), args.end_date.isoformat()) == expected


@pytest.mark.asyncio
@pytest.mark.parametrize("bad", [
    {}, {"date_mention": "yesterday"}, {"date_mention": None, "period": "last_year"},
    {"date_mention": "last year", "period": "last_year"},
])
async def test_missing_or_ungrounded_period_is_repaired_before_query(bad):
    application, tool, gateway = service([
        extraction(**bad) if bad else {},
        dict(action="spending_summary", date_mention="yesterday", period="yesterday"),
        TimeoutError(),
    ])
    await application.answer(UUID(int=1), ConversationRequest(
        text="Total spent yesterday?", reference_date="2026-01-01"))
    assert gateway.complete_json.await_count == 4
    assert len(tool.calls) == 1
    args, _ = tool.calls[0]
    assert args.start_date == args.end_date == date(2025, 12, 31)


@pytest.mark.asyncio
async def test_first_english_turn_in_auto_uses_english_when_profile_prefers_hindi():
    application, _, _ = service([
        {"plan": {"action": "clarify", "clarification_question": "Which month?"},
         "language": None},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="How much did I spend?", language_mode="auto", language="hi-IN"))
    assert result.status == "clarification"
    assert result.language == "en-IN"
    assert result.answer == "Which month?"


@pytest.mark.asyncio
async def test_english_correction_in_auto_is_isolated_from_hindi_profile_and_history():
    text = "I askked for a month"
    hindi = "\u0915\u094c\u0928 \u0938\u093e \u092e\u0939\u0940\u0928\u093e?"
    application, _, gateway = service([
        extraction(date_mention="a month", requires_date_clarification=True),
        {"plan": {"action": "clarify", "clarification_question": hindi}},
        {"plan": {"action": "clarify", "clarification_question": "Which month did you mean?"}},
    ])
    application.registry.execute = AsyncMock()
    result = await application.answer(UUID(int=1), ConversationRequest(
        text=text, language_mode="auto", language="hi-IN",
        history=[{"role":"assistant", "content":hindi}]))
    assert result.status == "clarification" and result.language == "en-IN"
    assert result.answer == "Which month did you mean?"
    application.registry.execute.assert_not_awaited()
    first, second, repair = gateway.complete_json.await_args_list
    assert [call.kwargs["task"] for call in (first, second, repair)] == ["extraction", "planning", "planning"]
    messages, schema = first.args
    assert len(messages) == 2 and messages[1]["content"] == text
    assert "language_preference" not in messages[0]["content"]
    assert schema["title"] == "TurnExtraction"
    assert '"language": "en-IN"' in second.args[0][0]["content"]
    assert repair.args[1]["title"] == "ConversationPlan"
    assert "language" not in second.args[1]["properties"]
    assert "period" not in second.args[1]["$defs"]["PlanningDecision"]["properties"]


@pytest.mark.asyncio
@pytest.mark.parametrize("mode, language, style, detected, explicit, expected", [
    ("selected", "hi-IN", "romanized", "en-IN", False, ("hi-IN", "romanized")),
    ("selected", "hi-IN", "native", "en-IN", True, ("en-IN", "native")),
    ("auto", "hi-IN", "native", "en-IN", False, ("en-IN", "native")),
    ("auto", "hi-IN", "romanized", None, False, ("hi-IN", "romanized")),
])
async def test_response_language_priority(mode, language, style, detected, explicit, expected):
    application, _, _ = service([
        extraction(language=detected, explicit_language=explicit),
        {"plan": {"action": "clarify", "clarification_question":
                  "Which period?" if expected[0] == "en-IN" else "Kaunsa period?"}},
    ])
    response = await application.answer(UUID(int=1), ConversationRequest(
        text="?" if detected is None else "Answer in English" if explicit else "What about fees?",
        language_mode=mode, language=language, script_style=style))
    assert (response.language, response.script_style) == expected


@pytest.mark.asyncio
async def test_new_period_follow_up_keeps_previous_report_scope():
    application, tool, _ = service([
        {"plan": {"action": "spending_summary", "date_mention": "Feb", "period": "month",
                  "month": 2, "year": 2026}, "language": "en-IN"},
        TimeoutError(),
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="How much in Feb?", reference_date="2026-12-28",
        previous_scope={"operation": "monthly_totals", "category": "groceries",
                        "start_date": "2026-03-01", "end_date": "2026-03-31"}))
    args, _ = tool.calls[0]
    assert args.category == "groceries"
    assert args.start_date == date(2026, 2, 1) and args.end_date == date(2026, 2, 28)
    assert result.scope.operation == "monthly_totals"
    assert result.scope.start_date == date(2026, 2, 1)


@pytest.mark.asyncio
async def test_ambiguous_date_never_queries_year_to_date():
    application, tool, _ = service([
        extraction(date_mention="a quarter", requires_date_clarification=True),
        {"plan": {"action": "spending_summary"}},
        {"plan": {"action": "clarify", "clarification_question": "Which quarter?"}},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(text="I meant a quarter"))
    assert result.answer == "Which quarter?"
    assert not tool.calls


@pytest.mark.asyncio
async def test_wrong_script_spending_narration_falls_back_to_english():
    application, _, _ = service([PLAN, {"template": "\u0916\u0930\u094d\u091a {period} {net_spent} {gross_spent} {refunds}"}])
    response = await application.answer(UUID(int=1), ConversationRequest(
        text="Groceries last month", language="hi-IN"))
    assert response.language == "en-IN" and response.narration_status == "fallback"
    assert "Recorded net spending" in response.answer


@pytest.mark.asyncio
async def test_direct_reply_retries_in_locked_language():
    application, _, _ = service([
        {"action": "respond", "kind": "greeting"},
        {"answer": "\u0928\u092e\u0938\u094d\u0924\u0947"},
        {"answer": "Hello!"},
    ])
    response = await application.answer(UUID(int=1), ConversationRequest(text="Hello", language="hi-IN"))
    assert response.language == "en-IN" and response.answer == "Hello!"

@pytest.mark.asyncio
async def test_pills_are_supported_deduplicated_and_backed_by_checks():
    application, _, gateway = service([PLAN, {"template": TEMPLATE,
        "follow_up_keys": ["channels", "channels", "unsupported", "monthly", "last_month"]}])
    response = await application.answer(UUID(int=1), ConversationRequest(
        text="Groceries last month", reference_date="2027-04-01"))
    assert [item.key for item in response.follow_ups] == ["channels", "this_month"]
    assert response.confidence.score == 4 and response.confidence.level == "high"
    assert "3 transactions" in response.verification.steps[-2].detail
    assert "1,550" in response.verification.steps[-1].detail
    assert "shortened" in response.verification.assumptions[-1]
    assert gateway.complete_json.await_count == 3


@pytest.mark.asyncio
async def test_pill_uses_originating_scope_even_when_planner_omits_it():
    application, tool, _ = service([TimeoutError()])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="Show total spending", follow_up_key="total", reference_date="2027-04-01",
        previous_scope=dict(operation="monthly_totals", category="groceries",
                            start_date="2027-03-01", end_date="2027-03-31")))
    args, _ = tool.calls[0]
    assert args.category.value == "groceries"
    assert args.start_date == date(2027, 3, 1)
    assert result.confidence.level == "moderate"
    assert any("previous" in note for note in result.verification.assumptions)


@pytest.mark.asyncio
async def test_clarification_pills_match_script_without_confidence():
    application, _, _ = service([
        extraction(language="hi-IN", script_style="romanized", date_mention="mahina",
                   requires_date_clarification=True),
        {"plan": {"action":"clarify", "clarification_question":"Kaunsa mahina?"}},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(text="Ek mahina"))
    assert result.confidence is None and result.verification is None
    assert result.follow_ups[0].question == "Pichle mahine ka?"


@pytest.mark.asyncio
@pytest.mark.parametrize("measure", ["net_spending", "income", "savings"])
@pytest.mark.parametrize("temporal", [
    dict(date_mention="monthly", period="monthly", requires_date_clarification=True),
    dict(date_mention="monthly", requires_date_clarification=True),
    dict(date_mention="monthly", period="month", requires_date_clarification=True),
    dict(),
    dict(granularity="month"),
])
@pytest.mark.parametrize("plan", [
    dict(action="financial_report", dimension="month"),
    dict(action="spending_breakdown", operation="monthly_totals"),
])
async def test_frequency_is_a_grouping_and_not_a_missing_period(measure, temporal, plan):
    application, _, gateway = service([
        extraction(**temporal),
        {"plan": {**plan, "measure": measure}},
        TimeoutError(),
    ])
    fetch = stub_report(application, ReportResult(
        spec=ReportSpec(dimension="month", measure=measure, ordering="group_asc"),
        rows=[ReportRow(label="2026-01", value=1000), ReportRow(label="2026-02", value=2000)],
        total=3000, first_record="2026-01-10", last_record="2026-02-05", unit="INR_paise"))
    text = "Show monthly " + ("spending" if measure == "net_spending" else measure)
    response = await application.answer(UUID(int=1), ConversationRequest(text=text, reference_date="2026-12-27"))
    spec = fetch.await_args.args[0]
    assert (spec.start_date, spec.end_date) == (date(2026, 1, 1), date(2026, 12, 27))
    assert (spec.measure, spec.dimension, spec.ordering) == (measure, "month", "group_asc")
    assert response.presentation.type == "line"
    assert response.execution.datasets["breakdown"].granularity == "month"
    assert gateway.complete_json.await_count == 3
    assert "financial_catalogue" in gateway.complete_json.await_args_list[1].args[0][0]["content"]


@pytest.mark.asyncio
async def test_explicit_period_and_filters_survive_weekly_grouping():
    application, _, _ = service([
        extraction(date_mention="last quarter", period="last_quarter"),
        {"plan": {"action": "financial_report", "dimension": "week", "payment_channel": "upi", "account_kind": "bank"}},
        TimeoutError(),
    ])
    fetch = stub_report(application, ReportResult(
        spec=ReportSpec(dimension="week"), rows=[], total=0, first_record=None, last_record=None,
        unit="INR_paise"))
    await application.answer(UUID(int=1), ConversationRequest(
        text="Weekly bank UPI spending last quarter", reference_date="2026-12-27"))
    spec = fetch.await_args.args[0]
    assert (spec.start_date, spec.end_date) == (date(2026, 7, 1), date(2026, 9, 30))
    assert (spec.dimension, spec.payment_channel, spec.account_kind) == ("week", "upi", "bank")


@pytest.mark.asyncio
async def test_unresolved_date_uses_clarification_after_failed_planner_repair():
    application, _, _ = service([
        extraction(date_mention="a month", requires_date_clarification=True),
        {"plan":{"action":"spending_summary"}}, {"plan":{"action":"spending_summary"}},
    ])
    application.registry.execute = AsyncMock()
    result = await application.answer(UUID(int=1), ConversationRequest(text="I asked for a month"))
    assert result.status == "clarification" and result.answer.endswith("?")
    application.registry.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_extra_date_parameters_are_not_used_for_an_undated_request():
    application, tool, _ = service([
        extraction(year_reference="this_year"), {"plan":{"action":"spending_summary"}}, TimeoutError(),
    ])
    await application.answer(UUID(int=1), ConversationRequest(
        text="How much have I spent?", reference_date="2026-10-31"))
    args = tool.calls[0][0]
    assert (args.start_date, args.end_date) == (date(2026,1,1), date(2026,10,31))


@pytest.mark.asyncio
@pytest.mark.parametrize("text,period,channel", [
    ("Show my spending by category for the last month",
     dict(date_mention="last month", period="last_month"), None),
    ("Break down my March 2026 UPI spending by category.",
     dict(date_mention="March 2026", period="calendar_month", year_reference="explicit",
          year=2026, month=3), "upi"),
])
async def test_period_never_adds_a_second_grouping(text, period, channel):
    # Replay the old extractor output that made both planner attempts fail.
    application, _, gateway = service([
        extraction(**period, granularity="month"),
        {"plan": {"action": "financial_report", "dimension": "category", "payment_channel": channel}},
        TimeoutError(),
    ])
    fetch = stub_report(application, ReportResult(
        spec=ReportSpec(dimension="category", payment_channel=channel),
        rows=[], total=0, first_record=None, last_record=None, unit="INR_paise"))
    await application.answer(UUID(int=1), ConversationRequest(text=text, reference_date="2026-04-01"))
    spec = fetch.await_args.args[0]
    assert (spec.start_date, spec.end_date) == (date(2026, 3, 1), date(2026, 3, 31))
    assert (spec.dimension, spec.payment_channel) == ("category", channel)
    first, second, *_ = gateway.complete_json.await_args_list
    assert "granularity" not in first.args[1]["properties"]
    assert "granularity" not in second.args[0][0]["content"]
    assert [c.kwargs["task"] for c in gateway.complete_json.await_args_list].count("planning") == 1


@pytest.mark.asyncio
async def test_two_groupings_can_clarify_without_querying():
    application, _, _ = service([
        extraction(), {"plan": {"action": "clarify",
                                "clarification_question": "Should I group by month or category?"}},
    ])
    application.registry.execute = AsyncMock()
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="Show monthly spending broken down by category"))
    assert result.status == "clarification"
    application.registry.execute.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("repeat", [False, True])
async def test_unrequested_report_filters_require_repair_or_clarification(repeat):
    bad = {"plan": dict(action="financial_report", dimension="category", payment_channel="upi",
                        category="food_delivery", account_kind="bank", reuse_scope=True)}
    good = {"plan": dict(action="financial_report", dimension="category", payment_channel="upi")}
    application, _, gateway = service([
        extraction(date_mention="March 2026", period="calendar_month", month=3,
                   year=2026, year_reference="explicit"),
        bad, bad if repeat else good, TimeoutError(),
    ])
    fetch = stub_report(application, ReportResult(
        spec=ReportSpec(dimension="category", payment_channel="upi"),
        rows=[], total=0, first_record=None, last_record=None, unit="INR_paise"))
    response = await application.answer(UUID(int=1), ConversationRequest(
        text="Break down my March 2026 UPI spending by category.", reference_date="2026-04-01"))
    assert "Unrequested filters: category, account_kind" in gateway.complete_json.await_args_list[2].args[0][-1]["content"]
    if repeat:
        assert response.status == "clarification"
        fetch.assert_not_awaited()
    else:
        fetch.assert_awaited_once()
        spec = fetch.await_args.args[0]
        assert (spec.payment_channel, spec.category, spec.account_kind) == ("upi", None, None)


@pytest.mark.asyncio
async def test_auto_correction_retries_missing_language():
    application, _, _ = service([
        extraction(language=None, date_mention="a month", requires_date_clarification=True),
        extraction(date_mention="a month", requires_date_clarification=True),
        {"plan": {"action": "clarify", "clarification_question": "Which month?"}},
    ])
    result = await application.answer(UUID(int=1), ConversationRequest(
        text="I askked for a month", language="hi-IN"))
    assert result.status == "clarification" and result.language == "en-IN"


@pytest.mark.asyncio
async def test_grouping_keeps_a_quoted_local_category_synonym():
    application, _, _ = service([
        extraction(language="hi-IN", script_style="romanized"),
        {"plan": dict(action="financial_report", dimension="month",
                      category="groceries", category_mention="kirana")},
        TimeoutError(),
    ])
    fetch = stub_report(application, ReportResult(
        spec=ReportSpec(dimension="month", category="groceries"),
        rows=[], total=0, first_record=None, last_record=None, unit="INR_paise"))
    await application.answer(UUID(int=1), ConversationRequest(
        text="Har mahine kirana pe kitna kharch hua?", reference_date="2026-04-01"))
    assert fetch.await_args.args[0].category == "groceries"
