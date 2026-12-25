from datetime import date
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.services.cash_flow import simulate
from app.schemas.simulation import CashFlowEvent, EventChange, SimulationInput


def event(number, day, direction, rupees, source="anticipated"):
    return CashFlowEvent(id=UUID(int=number), date=date(2027, 1, day),
                         direction=direction, amount_paise=rupees * 100,
                         label=f"Fixture event {number}", source=source)


def request(baseline_events, scenario_changes=(), **overrides):
    fields = dict(account_id=UUID(int=100), mode="future", start_date=date(2027, 1, 1),
                  end_date=date(2027, 1, 30), opening_balance_paise=12000 * 100,
                  events=baseline_events, changes=scenario_changes)
    fields.update(overrides)
    return SimulationInput(**fields)


def test_self_employed_delayed_customer_payment():
    events = (event(1, 3, "expense", 4000), event(2, 5, "income", 15000),
              event(3, 7, "expense", 10000), event(4, 10, "expense", 6000))
    inputs = request(events, (EventChange(event_id=UUID(int=2), date=date(2027, 1, 12)),))
    before = inputs.model_dump()
    result = simulate(inputs)
    assert result.baseline.gaps == ()
    gap, = result.scenario.gaps
    assert (gap.start_date, gap.last_shortfall_date, gap.recovery_date) == (
        date(2027, 1, 7), date(2027, 1, 11), date(2027, 1, 12))
    assert gap.duration_days == 5
    assert gap.peak_shortfall_paise == 8000 * 100
    assert result.scenario.days[-1].closing_balance_paise == 7000 * 100
    assert result.ending_balance_difference_paise == 0
    assert inputs.model_dump() == before


def test_salaried_unpaid_month_uses_same_engine():
    inputs = request(
        (event(1, 1, "income", 70000), event(2, 10, "expense", 40000)),
        (EventChange(event_id=UUID(int=1), amount_paise=0),),
        opening_balance_paise=100000 * 100,
    )
    result = simulate(inputs)
    assert result.baseline.days[-1].closing_balance_paise == 130000 * 100
    assert result.scenario.days[-1].closing_balance_paise == 60000 * 100
    assert result.ending_balance_difference_paise == -70000 * 100


def test_historical_avoided_purchase_increases_ending_position():
    purchase = event(1, 3, "expense", 8000, source="observed")
    result = simulate(request((purchase,), (EventChange(event_id=purchase.id, amount_paise=0),),
                              mode="historical"))
    assert result.ending_balance_difference_paise == 8000 * 100
    assert purchase.amount_paise == 8000 * 100


def test_income_delayed_beyond_horizon_leaves_gap_open():
    income = event(1, 5, "income", 10000)
    result = simulate(request(
        (income, event(2, 10, "expense", 5000)),
        (EventChange(event_id=income.id, date=date(2027, 2, 5)),),
        opening_balance_paise=0))
    gap, = result.scenario.gaps
    assert gap.recovery_date is None
    assert gap.duration_days == 21
    assert gap.peak_shortfall_paise == 500000


def test_same_day_netting_zero_balance_and_separate_gaps():
    result = simulate(request(
        (event(1, 1, "expense", 100), event(2, 2, "income", 100),
         event(3, 3, "expense", 50), event(4, 4, "income", 50),
         event(5, 4, "expense", 50)),
        opening_balance_paise=0))
    assert len(result.baseline.gaps) == 2
    assert result.baseline.gaps[0].duration_days == 1
    assert result.baseline.days[1].closing_balance_paise == 0
    assert result.baseline.gaps[1].peak_shortfall_paise == 5000


@pytest.mark.parametrize("overrides", [
    {"end_date": date(2026, 12, 31)},
    {"end_date": date(2027, 3, 2)},
    {"opening_balance_paise": 1.5},
    {"changes": (EventChange(event_id=UUID(int=99), amount_paise=0),)},
    {"events": (event(1, 1, "income", 1), event(1, 2, "income", 1))},
    {"mode": "historical"},
    {"changes": (EventChange(event_id=UUID(int=1), date=date(2026, 12, 31)),)},
])
def test_invalid_inputs(overrides):
    with pytest.raises(ValidationError):
        request((event(1, 1, "income", 1),), **overrides)


def test_empty_horizon_has_all_dates_and_no_gaps():
    result = simulate(request((), opening_balance_paise=0))
    assert len(result.baseline.days) == 30
    assert result.baseline.gaps == ()
    assert result.baseline == result.scenario
