from datetime import date
from types import SimpleNamespace
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.schemas.simulation import CashFlowEvent, EventChange, SimulationInput
from app.schemas.visualization import Metric, Dataset, DailyPoint, validate_selections
from app.services.cash_flow import simulate
from app.services.visualization import simulation_execution, overview_execution


def execution(change=None):
    expense = CashFlowEvent(id=UUID(int=1), date=date(2026,4,2), direction="expense",
                            amount_paise=2000, label="Bill", source="anticipated")
    income = CashFlowEvent(id=UUID(int=2), date=date(2026,4,4), direction="income",
                           amount_paise=3000, label="Income", source="anticipated")
    request = SimulationInput(account_id=UUID(int=3), mode="future", start_date=date(2026,4,1),
        end_date=date(2026,4,5), opening_balance_paise=1000, events=(expense,income),
        changes=() if change is None else (change,))
    return simulation_execution(request, simulate(request), date(2026,4,1))


def test_shortfall_metrics_dates_and_recovery_are_computed():
    result = execution()
    assert result.metrics["baseline.peak_shortfall"].value == 1000
    assert result.metrics["baseline.deficit_days"].value == 2
    assert result.metrics["baseline.first_shortfall"].value == "2026-04-02"
    assert result.metrics["baseline.recovery_date"].value == "2026-04-04"
    assert result.metrics["baseline.closing_balance"].value == 2000
    assert result.metrics["baseline.minimum_balance"].value == -1000


def test_postponing_expense_is_not_expense_reduction():
    result = execution(EventChange(event_id=UUID(int=1), date=date(2026,4,8)))
    assert result.metrics["expense_reduction"].value == 0
    assert result.metrics["closing_improvement"].value == 2000
    assert result.metrics["scenario.first_shortfall"].value is None
    assert result.metrics["scenario.first_shortfall"].unavailable_reason


def test_actual_amount_reduction_is_explicit():
    result = execution(EventChange(event_id=UUID(int=1), amount_paise=1500))
    assert result.metrics["expense_reduction"].value == 500


def test_validator_preserves_good_choices_and_drops_invalid_references():
    result = execution()
    choices = [
        {"type":"kpi_card","metric_ref":"baseline.closing_balance"},
        {"type":"scenario_comparison","dataset_ref":"comparison"},
        {"type":"kpi_card","metric_ref":"invented"},
        {"type":"cash_flow","dataset_ref":"comparison"},
        {"type":"arbitrary_code","dataset_ref":"baseline"},
        {"type":"kpi_card","metric_ref":"baseline.closing_balance"},
    ]
    assert len(validate_selections(choices,result)) == 2


def test_missing_balance_and_nonpositive_income_remain_unavailable():
    overview = SimpleNamespace(as_of=date(2026,4,1), period_start=date(2026,3,1),
        period_end=date(2026,3,31), available_balance_paise=0, balance_data_complete=False,
        income_paise=0, spending_paise=500, upcoming=[])
    result = overview_execution(overview)
    assert result.metrics["available_balance"].value is None
    assert result.metrics["savings_rate"].value is None
    assert not validate_selections([{"type":"kpi_card","metric_ref":"available_balance"}],result)


def test_typed_values_and_series_alignment_are_validated():
    with pytest.raises(ValidationError):
        Metric(label="Money",unit="INR_paise",value="500")
    with pytest.raises(ValidationError):
        Dataset(kind="comparison",label="Invalid",points=[DailyPoint(date=date(2026,4,1),balance_paise=500)])
