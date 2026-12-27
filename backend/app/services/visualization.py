"""Deterministic adapters from existing financial results to displayable facts."""
from decimal import Decimal
from typing import get_args

from app.services.financial_query import Granularity

from app.schemas.visualization import (
    ComponentSelection, ExecutionContext, ExecutionResult, Metric, Dataset, DailyPoint,
    CommitmentPoint, GroupPoint, validate_selections,
)
from app.visualizations.registry import CIRCULAR, ShareParams, supports_shares
from app.schemas.spending import SpendingSummary
from app.tools.breakdown import Breakdown
from app.tools.report import ReportResult


def spending_components(result: SpendingSummary | ReportResult | Breakdown,
                        execution: ExecutionResult, display: str | None,
                        suggestions: list[ComponentSelection], params: ShareParams | None = None) -> list[ComponentSelection]:
    """Plan and data determine the primary visual even if narration fails."""
    if isinstance(result, SpendingSummary):
        if not result.transaction_count:
            return []
        selected = validate_selections(suggestions, execution)
        if not any(item.metric_ref == "expenses" for item in selected):
            selected.insert(0, ComponentSelection(type="kpi_card", metric_ref="expenses"))
        return selected[:4]
    if not result.rows:
        return []
    components = []
    if isinstance(result, ReportResult):
        dataset = "breakdown"
        default = "bar"
        if result.spec.dimension in get_args(Granularity) and result.spec.ordering == "group_asc":
            default = "line"
    else:
        dataset = "months"
        default = "line"
    view = display or (default if len(result.rows) > 1 else "table")
    if view == "line" and len(result.rows) == 1:
        view = "table"
    if view in CIRCULAR and not supports_shares(execution.datasets[dataset].rows):
        view = "table"
    options = (params or ShareParams()) if view in CIRCULAR else None
    components.append(ComponentSelection(type=view, dataset_ref=dataset, params=options))
    return translated_components(components, execution, suggestions)


def translated_components(components: list[ComponentSelection], execution: ExecutionResult,
                          suggestions: list[ComponentSelection]) -> list[ComponentSelection]:
    """Keep translated labels only for the exact same verified fact and display."""
    selected = validate_selections(suggestions, execution)
    labels = {(item.type, item.metric_ref, item.dataset_ref): item.label for item in selected if item.label}
    return [item.model_copy(update={"label": labels.get(
        (item.type, item.metric_ref, item.dataset_ref), item.label)}) for item in components]


def spending_execution(result, reference_date, *, start=None, end=None):
    context = ExecutionContext(reference_date=reference_date, start_date=start, end_date=end)
    metrics = {}
    datasets = {}
    if hasattr(result, "net_spent_paise"):
        context.start_date, context.end_date = result.start_date, result.end_date
        metrics = {
            "expenses": Metric(label="Net spending", unit="INR_paise", value=result.net_spent_paise),
            "gross_purchases": Metric(label="Purchases", unit="INR_paise", value=result.gross_spent_paise),
            "refunds": Metric(label="Refunds", unit="INR_paise", value=result.refunds_paise),
        }
    elif hasattr(result, "total"):
        if start is None:
            context.start_date, context.end_date = result.first_record, result.last_record
        metrics["total"] = Metric(label=result.spec.measure.replace("_", " ").capitalize(),
                                 unit=result.unit, value=result.total)
        dimension = result.spec.dimension.replace("_", " ")
        title = metrics["total"].label if dimension == "total" else f"{metrics['total'].label} by {dimension}"
        datasets["breakdown"] = Dataset(kind="breakdown", label=title, granularity=(result.spec.dimension
            if result.spec.dimension in get_args(Granularity) else None),
            unit=result.unit, rows=[GroupPoint(label=row.label, value=row.value) for row in result.rows])
    else:
        datasets["months"] = Dataset(kind="breakdown", label="Monthly spending", granularity="month",
            rows=[GroupPoint(label=row.month.isoformat(), value=row.net_paise) for row in result.rows])
    return ExecutionResult(context=context, metrics=metrics, datasets=datasets)


def simulation_execution(request, result, reference_date):
    basis = "observed" if request.mode == "historical" else "projected"
    output = ExecutionResult(context=ExecutionContext(
        reference_date=reference_date, start_date=request.start_date, end_date=request.end_date,
        basis=basis, assumptions=[f"Opening balance INR {Decimal(request.opening_balance_paise)/100:.2f}",
                                 "Daily closing balances use end-of-day netting."]))
    for name, timeline in (("baseline", result.baseline), ("scenario", result.scenario)):
        state = basis if name == "baseline" else "hypothetical"
        days = timeline.days
        income = sum(day.income_paise for day in days)
        expenses = sum(day.expenses_paise for day in days)
        gap = timeline.gaps[0] if timeline.gaps else None
        values = {
            "income": ("Total income", income, "INR_paise"),
            "expenses": ("Total expenses", expenses, "INR_paise"),
            "net_cash_flow": ("Net cash flow", income-expenses, "INR_paise"),
            "closing_balance": ("Closing balance", days[-1].closing_balance_paise, "INR_paise"),
            "minimum_balance": ("Minimum daily closing balance", min(d.closing_balance_paise for d in days), "INR_paise"),
            "peak_shortfall": ("Peak funding shortfall", max(d.funding_required_paise for d in days), "INR_paise"),
            "deficit_days": ("Deficit days", sum(d.closing_balance_paise < 0 for d in days), "days"),
            "first_shortfall": ("First shortfall date", gap.start_date.isoformat() if gap else None, "date"),
            "recovery_date": ("First shortfall recovery", gap.recovery_date.isoformat() if gap and gap.recovery_date else None, "date"),
            "savings_rate": ("Savings rate", str(Decimal(income-expenses)*100/Decimal(income)) if income>0 else None, "percent"),
        }
        for key, (label, value, unit) in values.items():
            warning = key in ("peak_shortfall", "deficit_days") and value and value > 0
            output.metrics[f"{name}.{key}"] = Metric(label=label, unit=unit, value=value,
                basis=state, tone="warning" if warning else "neutral",
                unavailable_reason="Not applicable or insufficient income" if value is None else None)
        output.datasets[name] = Dataset(kind="cash_flow", label=name.title(),
            points=[DailyPoint(date=d.date, balance_paise=d.closing_balance_paise) for d in days])
    if [d.date for d in result.baseline.days] != [d.date for d in result.scenario.days]:
        raise ValueError("Comparison timelines must match")
    output.datasets["comparison"] = Dataset(kind="comparison", label="Baseline and scenario",
        points=[DailyPoint(date=a.date, balance_paise=a.closing_balance_paise,
                           alternative_paise=b.closing_balance_paise)
                for a,b in zip(result.baseline.days,result.scenario.days)])
    output.metrics["closing_improvement"] = Metric(label="Closing balance improvement", unit="INR_paise",
        value=result.ending_balance_difference_paise, basis="hypothetical",
        tone="positive" if result.ending_balance_difference_paise>0 else "neutral")
    events = {event.id:event for event in request.events}
    reduction = sum(events[c.event_id].amount_paise-c.amount_paise for c in request.changes
                    if c.amount_paise is not None and events[c.event_id].direction=="expense")
    output.metrics["expense_reduction"] = Metric(label="Expense reduction", unit="INR_paise",
        value=reduction, basis="hypothetical", tone="positive" if reduction>0 else "neutral")
    return output


def commitments_execution(flows, reference_date):
    events = [CommitmentPoint(date=f.scheduled_date, amount_paise=f.remaining_amount_paise,
        description=f.description, direction="income" if f.direction=="inflow" else "expense",
        status="anticipated") for f in flows if f.remaining_amount_paise>0]
    return ExecutionResult(context=ExecutionContext(reference_date=reference_date, basis="projected"),
        datasets={"commitments":Dataset(kind="commitments", label="Upcoming commitments",
                                       events=sorted(events,key=lambda e:e.date))})


def overview_execution(overview):
    metrics = {
        "available_balance": Metric(label="Available balance", unit="INR_paise",
            value=overview.available_balance_paise if overview.balance_data_complete else None,
            unavailable_reason=None if overview.balance_data_complete else "Incomplete balance snapshots"),
        "income": Metric(label="Total income", unit="INR_paise", value=overview.income_paise),
        "expenses": Metric(label="Total expenses", unit="INR_paise", value=overview.spending_paise),
        "net_cash_flow": Metric(label="Net cash flow", unit="INR_paise",
                               value=overview.income_paise-overview.spending_paise),
    }
    income = overview.income_paise
    metrics["savings_rate"] = Metric(label="Savings rate", unit="percent",
        value=str(Decimal(income-overview.spending_paise)*100/Decimal(income)) if income>0 else None,
        unavailable_reason=None if income>0 else "Income is not positive")
    result = commitments_execution(overview.upcoming, overview.as_of)
    result.context = ExecutionContext(reference_date=overview.as_of,
        start_date=overview.period_start, end_date=overview.period_end)
    result.metrics = metrics
    return result
