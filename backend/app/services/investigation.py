"""Execute a small ordered investigation with scoped reads and exact arithmetic."""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from app.dates import DateQuery, resolve_period
from app.repositories.financial import FinancialRepository
from app.schemas.financial import ListFilters
from app.schemas.conversation import Verification, VerificationStep
from app.schemas.investigation import InvestigationAction
from app.schemas.visualization import ComponentSelection, Dataset, ExecutionContext, ExecutionResult, GroupPoint, Metric
from app.tools.registry import ToolContext, ToolRegistry


def currency(paise: int) -> str:
    return f"₹{Decimal(paise) / 100:,.2f}".removesuffix(".00")


@dataclass
class InvestigationOutcome:
    execution: ExecutionResult
    components: list[ComponentSelection]
    verification: Verification
    facts: dict[str, str]


async def investigate(action: InvestigationAction, *, user_id: UUID, reference: date,
                      account_ids: tuple[UUID, ...] | None, requested_dates: DateQuery | None,
                      registry: ToolRegistry, session_factory) -> InvestigationOutcome:
    execution = ExecutionResult(context=ExecutionContext(reference_date=reference, assumptions=[
        "Recorded savings means income less net expenses, not spendable account cash.",
        "Historical spending is a reference rate, not a forecast. Future income and obligations may change.",
    ]))
    components: list[ComponentSelection] = []
    steps: list[VerificationStep] = []
    facts: dict[str, str] = {}
    reports = {}
    balances = {}
    rate_sources = {task.spending_task_id for task in action.tasks if task.kind == "runway"}

    for task in action.tasks:
        if task.kind == "report":
            query = task.date_query or requested_dates or DateQuery(period="this_year")
            start, end = resolve_period(query, reference)
            if end > reference:
                raise ValueError("Recorded-history queries cannot include future days")
            result = await registry.execute("financial_report", {
                **task.report.model_dump(mode="json"), "start_date": start, "end_date": end,
                "account_ids": account_ids,
            }, ToolContext(user_id, reference))
            reports[task.id] = (result, start, end)
            label = task.report.measure.replace("_", " ").capitalize()
            execution.metrics[task.id] = Metric(label=label, unit=result.unit, value=result.total)
            components.append(ComponentSelection(type="kpi_card", metric_ref=task.id))
            if task.report.dimension != "total" and len(result.rows) > 1 and task.id not in rate_sources:
                execution.datasets[task.id] = Dataset(kind="breakdown", label=label,
                    unit=result.unit, rows=[GroupPoint(label=row.label, value=row.value) for row in result.rows])
                components.append(ComponentSelection(type="table", dataset_ref=task.id))
            amount = f"{result.total:,}" if result.unit == "count" else currency(result.total)
            facts[task.id] = f"{label}: {amount} for {start:%d %b %Y} to {end:%d %b %Y}"
            steps.append(VerificationStep(key=task.id, label=task.question,
                detail=f"Recorded {task.report.measure.replace('_', ' ')} · {start:%d %b %Y} to {end:%d %b %Y}",
                status="completed" if result.rows else "limited"))

        elif task.kind == "cash_balance":
            async with session_factory() as session:
                accounts = await FinancialRepository(session).accounts(user_id, reference)
            selected = [account for account in accounts if account.kind in ("bank", "cash")
                        and account.currency_code == "INR" and
                        (account_ids is None or account.id in account_ids)]
            has_snapshot = bool(selected) and all(
                account.latest_balance is not None
                and account.latest_balance.as_of <= reference
                and account.latest_balance.balance_paise >= 0
                for account in selected
            )
            total = sum(account.latest_balance.balance_paise for account in selected) if has_snapshot else None
            snapshot_dates = sorted({account.latest_balance.as_of for account in selected if account.latest_balance is not None})
            date_label = (
                f"{snapshot_dates[0]:%d %b %Y}"
                if len(snapshot_dates) == 1
                else f"{snapshot_dates[0]:%d %b %Y} – {snapshot_dates[-1]:%d %b %Y}"
                if snapshot_dates
                else f"{reference:%d %b %Y}"
            )
            stale = bool(snapshot_dates) and snapshot_dates[0] < reference
            balances[task.id] = total
            execution.metrics[task.id] = Metric(
                label=f"Spendable cash (as of {date_label})" if has_snapshot else "Current spendable cash",
                unit="INR_paise",
                value=total,
                unavailable_reason=None if has_snapshot else "No recorded bank/cash balance snapshot on or before this date",
            )
            if total is not None:
                components.append(ComponentSelection(type="kpi_card", metric_ref=task.id))
            if stale and total is not None:
                execution.context.assumptions.append(
                    f"Spendable cash uses the latest recorded snapshot(s) as of {date_label}; later unrecorded movements are not reflected."
                )
            facts[task.id] = (
                f"Spendable bank and cash balance: {currency(total)} as of {date_label}"
                if total is not None
                else "Spendable cash is unavailable: no recorded bank/cash balance snapshot was found"
            )
            steps.append(VerificationStep(
                key=task.id,
                label=task.question,
                detail=f"{len(selected)} owned INR bank/cash accounts · latest snapshot {date_label}",
                status="completed" if has_snapshot else "limited",
            ))

        else:
            report, start, end = reports[task.spending_task_id]
            cash = balances[task.cash_task_id]
            months = (end.year - start.year) * 12 + end.month - start.month + 1
            complete = (start.day == 1 and end.day == monthrange(end.year, end.month)[1]
                        and end < reference and 1 <= months <= 12 and len(report.rows) == months)
            if cash is None or not complete or report.total < months:
                reason = ("a current cash balance" if cash is None else
                          "complete monthly spending history" if not complete else "positive net spending")
                facts[task.id] = f"Runway could not be estimated from verified inputs; {reason} is missing"
                steps.append(VerificationStep(key=task.id, label=task.question,
                    detail=f"Needs {reason}", status="limited"))
                continue
            async with session_factory() as session:
                repository = FinancialRepository(session)
                principal = await repository.loan_principal_paid(user_id, start, end, account_ids)
                planned = await repository.planned_cash_flows(user_id, ListFilters(
                    start_date=reference, end_date=reference + timedelta(days=29), as_of=reference),
                    paginate=False, currency_code="INR")
            scheduled = sum(item.remaining_amount_paise for item in planned if item.direction == "outflow"
                            and (account_ids is None or item.account_id in account_ids))
            history = (Decimal(report.total + principal) / Decimal(months)).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP)
            # Scheduled payments are a floor: cash cannot last as if they were smaller.
            monthly = max(history, Decimal(scheduled))
            monthly_paise = int(monthly)
            runway = (Decimal(cash) / monthly).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
            execution.metrics[task.id + "_monthly"] = Metric(
                label="Monthly cash need", unit="INR_paise", value=monthly_paise)
            execution.metrics[task.id + "_months"] = Metric(
                label="Runway at current cash", unit="months", value=str(runway), basis="projected")
            components.extend((ComponentSelection(type="kpi_card", metric_ref=task.id + "_monthly"),
                               ComponentSelection(type="kpi_card", metric_ref=task.id + "_months")))
            month_word = "month" if months == 1 else "months"
            basis = (f"scheduled payments of {currency(scheduled)} due in the next 30 days" if scheduled > history
                     else f"average spending plus loan principal over {months} complete {month_word}")
            statement = (f"At a monthly cash need of {currency(monthly_paise)}, based on {basis}, "
                         f"today's cash covers about {runway} months, assuming no income. "
                         "The cash available when a future break starts is not yet known")
            if task.duration_months is not None:
                needed = monthly_paise * task.duration_months
                difference = cash - needed
                statement += (f". A {task.duration_months}-month break would need about {currency(needed)}; "
                              + (f"current cash exceeds that by {currency(difference)}" if difference >= 0
                                 else f"current cash falls short by {currency(-difference)}"))
                execution.metrics[task.id + "_need"] = Metric(
                    label="Cash needed for the break", unit="INR_paise", value=needed, basis="projected")
            facts[task.id] = statement
            steps.append(VerificationStep(key=task.id, label=task.question,
                detail=f"Current cash ÷ the larger of average spending plus loan principal ({months} months) and the next 30 days of scheduled payments; zero income assumed"))

    return InvestigationOutcome(execution=execution, components=components[:8],
        verification=Verification(steps=steps, assumptions=execution.context.assumptions),
        facts=facts)
