"""Pure daily calculations. Negative balances represent cumulative unmet funding."""
from collections import defaultdict
from datetime import timedelta

from app.schemas.simulation import (
    DailyBalance, FundingGap, SimulationInput, SimulationResult, TimelineResult,
)


def _calculate(request: SimulationInput, *, apply_changes: bool) -> TimelineResult:
    changes = {change.event_id: change for change in request.changes} if apply_changes else {}
    income = defaultdict(int)
    expenses = defaultdict(int)
    other = defaultdict(int)
    for event in (*request.events, *(request.added_events if apply_changes else ())):
        change = changes.get(event.id)
        event_date = change.date if change and change.date is not None else event.date
        amount = change.amount_paise if change and change.amount_paise is not None else event.amount_paise
        if event.direction == "income":
            income[event_date] += amount
        elif event.direction == "expense":
            expenses[event_date] += amount
        else:
            # Transfers, reversals and adjustments affect cash but are not earnings or purchases.
            other[event_date] += amount if event.direction == "other_inflow" else -amount

    days = []
    gaps = []
    balance = request.opening_balance_paise
    current_date = request.start_date
    gap_start = None
    peak_shortfall = 0
    while current_date <= request.end_date:
        closing = balance + income[current_date] - expenses[current_date] + other[current_date]
        shortfall = max(0, -closing)
        days.append(DailyBalance(
            date=current_date, opening_balance_paise=balance,
            income_paise=income[current_date], expenses_paise=expenses[current_date],
            other_net_paise=other[current_date], closing_balance_paise=closing, funding_required_paise=shortfall,
        ))
        if shortfall:
            if gap_start is None:
                gap_start = current_date
            peak_shortfall = max(peak_shortfall, shortfall)
        elif gap_start is not None:
            gaps.append(FundingGap(
                start_date=gap_start, last_shortfall_date=current_date - timedelta(days=1),
                recovery_date=current_date, duration_days=(current_date - gap_start).days,
                peak_shortfall_paise=peak_shortfall,
            ))
            gap_start = None
            peak_shortfall = 0
        balance = closing
        current_date += timedelta(days=1)

    if gap_start is not None:
        gaps.append(FundingGap(
            start_date=gap_start, last_shortfall_date=request.end_date, recovery_date=None,
            duration_days=(request.end_date - gap_start).days + 1,
            peak_shortfall_paise=peak_shortfall,
        ))
    return TimelineResult(days=tuple(days), gaps=tuple(gaps))


def simulate(request: SimulationInput) -> SimulationResult:
    """Compare observed/anticipated baseline with explicit hypothetical event edits."""
    baseline = _calculate(request, apply_changes=False)
    scenario = _calculate(request, apply_changes=True)
    return SimulationResult(
        baseline=baseline, scenario=scenario,
        ending_balance_difference_paise=(
            scenario.days[-1].closing_balance_paise - baseline.days[-1].closing_balance_paise
        ),
        applied_changes=request.changes,
        added_events=request.added_events,
    )
