"""Offline tests for eval grading regressions, with no provider calls."""
import pytest
from scripts.eval_analyst import contains_amount, evaluate, lookup


@pytest.mark.parametrize("text,expected", [
    ("Total: INR 21,930.00.", 2193000),
    ("Net INR 1,550.00, refund INR 150.00.", 155000),
    ("INR -150.00.", -15000),
    ("\u20b91,00,000.50", 10000050),
])
def test_currency_amounts_at_sentence_boundaries(text, expected):
    assert contains_amount(text, expected)


def test_dates_and_wrong_amounts_cannot_satisfy_financial_claim():
    assert not contains_amount("March 2026", 202600)
    assert not contains_amount("INR 155.00", 155000)


def test_no_currency_allows_duration_but_blocks_invented_rupees():
    turn = {"plan": {}, "tools": [], "checks": {}, "no_currency": True}
    assert not any(evaluate(turn, {}, [], {"answer": "I can't project a 6-month break yet."}).values())
    failures = evaluate(turn, {}, [], {"answer": "You would have ₹60,000 left."})
    assert failures["answer"][0]["check"] == "no invented currency amount"


def test_grading_keeps_plan_and_answer_failures_independent():
    turn = {"plan":{"operation":"highest_month"}, "tools":["spending_breakdown"],
            "checks":{}, "amount":2183000}
    failures = evaluate(turn, {"operation":"list_months"}, ["spending_breakdown"],
                        {"answer":"March 2026 (INR 21,830.00)."})
    assert failures["plan"]
    assert failures["execution"] == []
    assert failures["answer"] == []


def test_missing_response_and_nonreconciling_rows_fail():
    turn = {"plan":{}, "tools":[], "checks":{"report.total":500}, "reconcile":True}
    response = {"answer":"Here is the report.", "report":{"total":500,"rows":[{"value":400}]}}
    failures = evaluate(turn, {}, [], response)
    assert any(item["check"] == "groups reconcile" for item in failures["answer"])
    assert evaluate(turn, {}, [], {})["answer"]
    assert lookup({"rows":[{"month":"2026-03"}]}, ["rows","*","month"]) == ["2026-03"]


@pytest.mark.asyncio
async def test_call_limit_includes_retries_across_turns():
    from types import SimpleNamespace
    from unittest.mock import AsyncMock
    from scripts.eval_analyst import TraceGateway

    provider = SimpleNamespace(complete_json=AsyncMock(side_effect=[TimeoutError(), {}]))
    gateway = TraceGateway(provider, max_calls=2)
    with pytest.raises(TimeoutError):
        await gateway.complete_json([], {"title": "TurnExtraction"})
    await gateway.complete_json([], {"title": "TurnExtraction"})
    gateway.calls.clear()
    with pytest.raises(RuntimeError, match="budget exhausted"):
        await gateway.complete_json([], {"title": "ConversationPlan"})
    assert provider.complete_json.await_count == gateway.total_calls == 2


def test_pill_grader_rejects_unnecessary_planning():
    turn = {"plan": {}, "tools": [], "checks": {}, "stages": ["InterpreterReply"]}
    response = {"answer": "Recorded expenses"}
    assert not any(evaluate(turn, {}, [], response, ["InterpreterReply"]).values())
    result = evaluate(turn, {}, [], response, ["ConversationPlan", "InterpreterReply"])
    assert result["execution"][0]["check"] == "model stages"


def test_eval_suite_ids_and_fixtures():
    import json
    from scripts.eval_analyst import SUITE
    from app.schemas.conversation import ConversationRequest
    from app.services.answer_details import suggested_question

    suite = json.loads(SUITE.read_text(encoding="utf8"))
    ids = set()
    for case in suite["cases"]:
        assert case["id"] not in ids
        ids.add(case["id"])
        for turn in case["turns"]:
            request = ConversationRequest(text=turn["text"], follow_up_key=turn.get("follow_up_key"))
            if request.follow_up_key:
                assert suggested_question(request.text)[0] == request.follow_up_key
            assert {"tools", "plan", "checks"} <= turn.keys()
