"""Scheduled inflows and outflows still unpaid in a bounded window. Read-only."""
from dataclasses import dataclass
from datetime import date, timedelta
from uuid import UUID

from app.dates import DateQuery, resolve_period
from app.repositories.financial import FinancialRepository
from app.schemas.conversation import Verification, VerificationStep
from app.schemas.financial import ListFilters
from app.schemas.visualization import (
    ComponentSelection, Dataset, ExecutionContext, ExecutionResult, GroupPoint, Metric,
)
from app.services.investigation import currency

DEFAULT_DAYS, MAX_DAYS, LISTED = 30, 60, 8


@dataclass
class UpcomingOutcome:
    execution: ExecutionResult
    components: list[ComponentSelection]
    verification: Verification
    facts: dict[str, str]
    has_items: bool


def window(reference: date, horizon_days: int | None, requested: DateQuery | None):
    """A future period named by the user wins. Otherwise count from the reference date."""
    if requested:
        start, end = resolve_period(requested, reference)
        if end < reference:
            raise ValueError("Upcoming obligations need today or a future period")
        start = max(start, reference)
    else:
        start = reference
        end = reference + timedelta(days=(horizon_days or DEFAULT_DAYS) - 1)
    return start, min(end, reference + timedelta(days=MAX_DAYS - 1))


async def upcoming_obligations(*, user_id: UUID, reference: date, account_ids, horizon_days,
                               requested_dates, session_factory) -> UpcomingOutcome:
    start, end = window(reference, horizon_days, requested_dates)
    if start > end:
        raise ValueError(f"I can list scheduled items up to {MAX_DAYS} days ahead")
    async with session_factory() as session:
        repository = FinancialRepository(session)
        planned = await repository.planned_cash_flows(user_id, ListFilters(
            start_date=start, end_date=end, as_of=reference), paginate=False, currency_code="INR")
        accounts = await repository.accounts(user_id, reference)
    chosen = [item for item in planned if item.remaining_amount_paise > 0
              and (account_ids is None or item.account_id in account_ids)]
    outflows = [item for item in chosen if item.direction == "outflow"]
    due = sum(item.remaining_amount_paise for item in outflows)
    expected = sum(item.remaining_amount_paise for item in chosen if item.direction == "inflow")
    cash_accounts = [a for a in accounts if a.kind in ("bank", "cash") and a.currency_code == "INR"
                     and (account_ids is None or a.id in account_ids)]
    known = bool(cash_accounts) and all(
        a.latest_balance is not None and a.latest_balance.as_of <= reference for a in cash_accounts)
    cash = sum(a.latest_balance.balance_paise for a in cash_accounts) if known else None

    assumptions = [
        "Only scheduled items recorded in Preksha are included. Everyday spending is not.",
        "Unpaid items dated before this window are not included.",
        "Expected income is not guaranteed and is not counted in cash left after obligations.",
    ]
    execution = ExecutionResult(context=ExecutionContext(
        reference_date=reference, start_date=start, end_date=end, basis="projected",
        assumptions=assumptions))
    period = f"{start:%d %b %Y} to {end:%d %b %Y}"
    execution.metrics["due"] = Metric(label="Scheduled payments", unit="INR_paise", value=due, basis="projected")
    components = [ComponentSelection(type="kpi_card", metric_ref="due")]
    facts = {"due": f"Scheduled payments from {period}: {currency(due)}"}
    if outflows:
        rows = [GroupPoint(label=f"{item.scheduled_date:%d %b} · {item.description}",
                           value=item.remaining_amount_paise) for item in outflows]
        execution.datasets["obligations"] = Dataset(kind="breakdown", label="Scheduled payments", rows=rows)
        components.append(ComponentSelection(type="table", dataset_ref="obligations"))
        listed = "; ".join(f"{row.label}: {currency(row.value)}" for row in rows[:LISTED])
        if len(rows) > LISTED:
            listed += f"; and {len(rows) - LISTED} more in the table"
        facts["items"] = listed
    if expected:
        execution.metrics["expected"] = Metric(label="Expected income", unit="INR_paise",
                                               value=expected, basis="projected")
        components.append(ComponentSelection(type="kpi_card", metric_ref="expected"))
        facts["expected"] = f"Expected income in the same period: {currency(expected)}"
    if cash is not None:
        as_of = min(a.latest_balance.as_of for a in cash_accounts)
        left = cash - due
        execution.metrics["left"] = Metric(
            label="Cash left after scheduled payments", unit="INR_paise", value=left,
            basis="projected", tone="warning" if left < 0 else "neutral")
        components.append(ComponentSelection(type="kpi_card", metric_ref="left"))
        facts["left"] = (f"Recorded cash of {currency(cash)} as of {as_of:%d %b %Y}, less these payments, "
                         f"leaves {currency(left)} before any new income or everyday spending")
    steps = [VerificationStep(key="scheduled", label="Scheduled items", detail=f"{len(chosen)} unpaid · {period}",
                              status="completed" if chosen else "limited"),
             VerificationStep(key="cash", label="Recorded cash",
                              detail="Latest bank and cash snapshots" if known else "No complete balance snapshot",
                              status="completed" if known else "limited")]
    return UpcomingOutcome(execution, components, Verification(steps=steps, assumptions=assumptions),
                           facts, bool(chosen))
