"""Acceptance calculations for PREKSHA_MVP.md using the persisted fixture format."""
import json
from datetime import date, timedelta
from pathlib import Path
from uuid import UUID

import pytest

from app.schemas.simulation import CashFlowEvent, EventChange, SimulationInput
from app.services.cash_flow import simulate


@pytest.fixture
def dataset():
    return json.loads((Path(__file__).resolve().parents[2] / "data/mvp_finances.json").read_text())


def march_input(data, *, due_dates):
    """Fixture-specific construction, with complete settlements for every March plan."""
    bank = data["scenarios"]["bank_account_id"]
    events = []
    if due_dates:
        for plan in data["planned_cash_flows"]:
            if not plan["scheduled_date"].startswith("2026-03"):
                continue
            settlements = [row for row in data["ledger_entries"]
                           if row["account_id"] == bank and row["planned_cash_flow_id"] == plan["id"]]
            assert sum(abs(row["amount_paise"]) for row in settlements) == plan["amount_paise"]
            inflow = plan["direction"] == "inflow"
            events.append(CashFlowEvent(
                id=plan["id"],
                date=settlements[0]["occurred_on"] if inflow else plan["scheduled_date"],
                direction="income" if inflow else "expense",
                amount_paise=plan["amount_paise"], label=plan["description"],
                source="observed" if inflow else "commitment",
            ))
    else:
        for row in data["ledger_entries"]:
            if row["account_id"] == bank:
                events.append(CashFlowEvent(
                    id=row["id"], date=row["occurred_on"],
                    direction="income" if row["amount_paise"] > 0 else "expense",
                    amount_paise=abs(row["amount_paise"]), label=row["description"], source="observed",
                ))
    opening = next(row["balance_paise"] for row in data["account_balances"]
                   if row["account_id"] == bank and row["as_of"] == "2026-02-28")
    return SimulationInput(account_id=bank, mode="historical", start_date="2026-03-01",
                           end_date="2026-03-31", opening_balance_paise=opening, events=events)


def april_input(data, payment_date):
    events = tuple(CashFlowEvent(
        id=row["id"], date=row["scheduled_date"],
        direction="income" if row["direction"] == "inflow" else "expense",
        amount_paise=row["amount_paise"], label=row["description"], source="anticipated",
    ) for row in data["planned_cash_flows"] if row["scheduled_date"].startswith("2026-04"))
    return SimulationInput(
        account_id=data["scenarios"]["bank_account_id"], mode="future",
        start_date="2026-04-01", end_date="2026-04-30",
        opening_balance_paise=data["scenarios"]["april_opening_balance_paise"], events=events,
        changes=(EventChange(event_id=data["scenarios"]["april_income_id"], date=payment_date),),
    )


def with_changes(request, changes):
    return SimulationInput.model_validate({**request.model_dump(), "changes": changes})


def test_mvp_1_actual_settlement_and_due_date_shortfall(dataset):
    actual = simulate(march_input(dataset, due_dates=False)).baseline
    assert actual.gaps == ()
    assert min(day.closing_balance_paise for day in actual.days) == 400000
    assert actual.days[-1].closing_balance_paise == 1100000

    due = simulate(march_input(dataset, due_dates=True)).baseline
    gap, = due.gaps
    assert (gap.start_date, gap.last_shortfall_date, gap.recovery_date) == (
        date(2026, 3, 8), date(2026, 3, 15), date(2026, 3, 16))
    assert gap.duration_days == 8
    assert gap.peak_shortfall_paise == 400000
    assert due.days[-1].closing_balance_paise == actual.days[-1].closing_balance_paise


@pytest.mark.parametrize("change,peak,closing,expense_total", [
    ({"amount_paise": 200000}, 200000, 1300000, 1400000),
    ({"date": "2026-03-18"}, 0, 1100000, 1600000),
])
def test_mvp_2_evaluate_purchase_alternatives(dataset, change, peak, closing, expense_total):
    original = march_input(dataset, due_dates=True)
    before = original.model_dump()
    edited = with_changes(original, [EventChange(
        event_id=dataset["scenarios"]["march_purchase_id"], **change)])
    result = simulate(edited)
    assert max(day.funding_required_paise for day in result.scenario.days) == peak
    assert result.scenario.days[-1].closing_balance_paise == closing
    assert sum(day.expenses_paise for day in result.scenario.days) == expense_total
    assert original.model_dump() == before
    if peak == 0:
        assert result.scenario.gaps == ()
        assert min(day.closing_balance_paise for day in result.scenario.days) == 0
        assert result.ending_balance_difference_paise == 0


def test_mvp_3_ten_day_income_delay(dataset):
    result = simulate(april_input(dataset, date(2026, 4, 16)))
    assert result.baseline.gaps == ()
    assert result.scenario.gaps == ()
    assert min(day.closing_balance_paise for day in result.scenario.days) == 0
    assert result.scenario.days[-1].closing_balance_paise == 1100000


def test_mvp_4_four_additional_days_preserves_purchase(dataset):
    original = april_input(dataset, date(2026, 4, 16))
    before = original.model_dump()
    previous_date = original.changes[0].date
    followup = with_changes(original, [EventChange(
        event_id=original.changes[0].event_id, date=previous_date + timedelta(days=4))])
    result = simulate(followup)
    gap, = result.scenario.gaps
    assert (gap.start_date, gap.last_shortfall_date, gap.recovery_date) == (
        date(2026, 4, 18), date(2026, 4, 19), date(2026, 4, 20))
    assert gap.duration_days == 2
    assert gap.peak_shortfall_paise == 400000
    purchase = next(event for event in followup.events
                    if event.id == UUID(dataset["scenarios"]["april_purchase_id"]))
    assert purchase.date == date(2026, 4, 18)
    assert purchase.amount_paise == 400000
    assert original.model_dump() == before


def test_fixture_bank_balances_reconcile_and_transfer_is_not_spending(dataset):
    bank = dataset["scenarios"]["bank_account_id"]
    rows = [row for row in dataset["ledger_entries"] if row["account_id"] == bank]
    assert 1200000 + sum(row["amount_paise"] for row in rows) == 1100000
    assert sum(-row["amount_paise"] for row in rows if row["kind"] == "expense") == 1250000
    transfers = [row["amount_paise"] for row in dataset["ledger_entries"]
                 if row["movement_group_id"] is not None]
    assert sum(transfers) == 0
    for row in dataset["planned_cash_flows"]:
        if row["category"] in ("education", "loan_repayment"):
            assert row["is_essential"]
            assert not row["allows_reduction"]
            assert not row["allows_postponement"]
