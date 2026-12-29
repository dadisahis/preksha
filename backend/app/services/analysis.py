"""Period comparison, savings rate and fixed versus variable spending. Read-only, exact arithmetic."""
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from uuid import UUID

from app.categories import SpendingCategory, resolve_categories
from app.dates import DateQuery, resolve_period
from app.repositories.financial import FinancialRepository
from app.schemas.conversation import Verification, VerificationStep
from app.schemas.visualization import (
    ComponentSelection, Dataset, ExecutionContext, ExecutionResult, GroupPoint, Metric,
)
from app.services.investigation import currency
from app.tools.registry import ToolContext

C = SpendingCategory
# A category rule, not a judgement about this person. Shown to the user as an assumption.
FIXED = {C.RENT, C.UTILITIES, C.INSURANCE, C.EDUCATION, C.LOAN_INTEREST, C.SUBSCRIPTIONS, C.FAMILY_SUPPORT}
BUSINESS = {C.BUSINESS_EXPENSES, C.INVENTORY, C.CUSTOMER_REFUND}
DEFAULT_PERIOD = {"period_comparison": "this_month", "savings_rate": "last_n_months",
                  "fixed_vs_variable": "last_n_months"}


@dataclass
class AnalysisOutcome:
    execution: ExecutionResult
    components: list[ComponentSelection]
    verification: Verification
    facts: dict[str, str]
    has_data: bool


def month_end(day: date) -> bool:
    return day.day == monthrange(day.year, day.month)[1]


def shift_months(day: date, months: int) -> date:
    index = day.year * 12 + day.month - 1 - months
    year, month = index // 12, index % 12 + 1
    last = monthrange(year, month)[1]
    return date(year, month, last if month_end(day) else min(day.day, last))


def previous_window(start: date, end: date, period: str, count: int | None, compare_to: str):
    """Compare like with like: a part month is compared with the same part of the earlier month."""
    spanned = (end.year - start.year) * 12 + end.month - start.month + 1
    if compare_to == "same_period_last_year":
        months = 12
    elif period.startswith("last_n_") or period.startswith("next_n_"):
        unit = {"months": 1, "quarters": 3, "years": 12}.get(period.rsplit("_", 1)[1])
        months = unit * count if unit else None
    elif "quarter" in period:
        months = 3
    elif "year" in period:
        months = 12
    elif "month" in period or (start.day == 1 and month_end(end)):
        months = spanned if period == "custom" else 1
    else:
        months = None
    if months is None:
        length = end - start
        return start - timedelta(days=1) - length, start - timedelta(days=1)
    return shift_months(start, months), shift_months(end, months)


def span(start: date, end: date) -> str:
    return f"{start:%d %b %Y} to {end:%d %b %Y}"


def percent(part: int, whole: int) -> str:
    return str((Decimal(part) * 100 / whole).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def name(label: str) -> str:
    return label.replace("_", " ").capitalize()


async def analyse(kind: str, *, user_id: UUID, reference: date, account_ids, requested_dates,
                  compare_to: str, category, registry, session_factory) -> AnalysisOutcome:
    query = requested_dates or DateQuery(period=DEFAULT_PERIOD[kind],
                                         count=3 if DEFAULT_PERIOD[kind] == "last_n_months" else None)
    start, end = resolve_period(query, reference)
    if start > reference:
        raise ValueError("This analysis uses recorded history, so choose a past or current period")
    end = min(end, reference)
    context = ToolContext(user_id, reference)

    async def report(measure, dimension, first, last):
        return await registry.execute("financial_report", {
            "measure": measure, "dimension": dimension, "category": category,
            "start_date": first, "end_date": last, "account_ids": account_ids}, context)

    execution = ExecutionResult(context=ExecutionContext(
        reference_date=reference, start_date=start, end_date=end))
    components: list[ComponentSelection] = []
    facts: dict[str, str] = {}
    notes = execution.context.assumptions

    def money(key, label, value):
        execution.metrics[key] = Metric(label=label, unit="INR_paise", value=value)
        components.append(ComponentSelection(type="kpi_card", metric_ref=key))

    def table(key, label, rows):
        if rows:
            execution.datasets[key] = Dataset(kind="breakdown", label=label,
                                              rows=[GroupPoint(label=a, value=b) for a, b in rows])
            components.append(ComponentSelection(type="table", dataset_ref=key))

    if kind == "period_comparison":
        first, last = previous_window(start, end, query.period.value, query.count, compare_to)
        now = await report("net_spending", "category", start, end)
        before = await report("net_spending", "category", first, last)
        has_data = bool(now.rows or before.rows)
        money("current", "Net spending, this period", now.total)
        money("previous", "Net spending, earlier period", before.total)
        facts["current"] = f"Net spending from {span(start, end)}: {currency(now.total)}"
        facts["previous"] = f"Net spending from {span(first, last)}: {currency(before.total)}"
        if not before.rows:
            facts["change"] = "There are no recorded expenses in the earlier period, so a change cannot be judged"
        else:
            change = now.total - before.total
            money("change", "Change", change)
            text = ("No change in net spending" if change == 0 else
                    f"Spending is {'up' if change > 0 else 'down'} by {currency(abs(change))}")
            if change and before.total > 0:
                text += f" ({percent(abs(change), before.total)}%)"
            facts["change"] = text
            new, old = ({r.label: r.value for r in x.rows} for x in (now, before))
            deltas = sorted(((key, new.get(key, 0) - old.get(key, 0)) for key in new.keys() | old.keys()),
                            key=lambda item: (-abs(item[1]), item[0]))
            deltas = [item for item in deltas if item[1]]
            table("drivers", "Change by category", [(name(k), v) for k, v in deltas])
            if deltas:
                facts["drivers"] = "Biggest changes: " + "; ".join(
                    f"{name(k)} {'up' if v > 0 else 'down'} {currency(abs(v))}" for k, v in deltas[:3])
        notes.append("Net spending is purchases less refunds. Transfers and loan principal are excluded.")
        period = f"{span(start, end)} compared with {span(first, last)}"

    elif kind == "savings_rate":
        income = await report("income", "total", start, end)
        spent = await report("net_spending", "total", start, end)
        has_data = bool(income.rows or spent.rows)
        saved = income.total - spent.total
        money("income", "Recorded income", income.total)
        money("spent", "Net spending", spent.total)
        money("saved", "Income less spending", saved)
        facts["income"] = f"Recorded income from {span(start, end)}: {currency(income.total)}"
        facts["spent"] = f"Net spending in the same period: {currency(spent.total)}"
        if income.total > 0:
            rate = percent(saved, income.total)
            execution.metrics["rate"] = Metric(label="Savings rate", unit="percent", value=rate)
            components.append(ComponentSelection(type="kpi_card", metric_ref="rate"))
            facts["rate"] = f"Savings rate: {rate}% ({currency(saved)} of income)"
        else:
            facts["rate"] = "A savings rate cannot be calculated without recorded income in this period"
        notes.append("Savings here is income less net spending. Loan principal repayments are not "
                     "deducted, so this is not the change in your bank balance.")
        period = span(start, end)

    else:
        result = await report("net_spending", "category", start, end)
        async with session_factory() as session:
            principal = await FinancialRepository(session).loan_principal_paid(
                user_id, start, end, account_ids)
        has_data = bool(result.rows or principal)
        fixed_names, business_names = {c.value for c in FIXED}, {c.value for c in BUSINESS}
        groups = {"fixed": 0, "variable": 0, "business": 0, "unclassified": 0}
        for row in result.rows:
            group = ("fixed" if row.label in fixed_names else "business" if row.label in business_names
                     else "unclassified" if row.label == "uncategorized" else "variable")
            groups[group] += row.value
        months = (end.year - start.year) * 12 + end.month - start.month + 1
        whole = start.day == 1 and month_end(end)
        labels = {"fixed": "Fixed spending", "variable": "Variable spending",
                  "business": "Business costs", "unclassified": "Uncategorised"}
        for key, value in groups.items():
            if key in ("business", "unclassified") and not value:
                continue
            money(key, labels[key], value)
            text = f"{labels[key]}: {currency(value)}"
            if result.total > 0 and value >= 0:
                text += f" ({percent(value, result.total)}% of net spending)"
            if whole and months > 1:
                average = int((Decimal(value) / months).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
                text += f", about {currency(average)} a month"
            facts[key] = text
        if principal:
            money("principal", "Loan principal repaid", principal)
            facts["principal"] = (f"Loan principal repaid, a fixed cash payment outside spending: "
                                  f"{currency(principal)}")
        table("categories", "Spending by category", [
            (f"{name(r.label)} ({'fixed' if r.label in fixed_names else 'business' if r.label in business_names else 'unclassified' if r.label == 'uncategorized' else 'variable'})",
             r.value) for r in result.rows])
        notes.append("Fixed means rent, utilities, insurance, education, loan interest, subscriptions "
                     "and family support. This is a category rule and may not match your commitments.")
        period = span(start, end)

    if category:
        notes.append("Limited to " + ", ".join(name(c.value) for c in resolve_categories(category)) + ".")
    steps = [VerificationStep(key="period", label="Period", detail=period,
                              status="completed" if has_data else "limited")]
    return AnalysisOutcome(execution, components[:8], Verification(steps=steps, assumptions=notes),
                           facts, has_data)
