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
