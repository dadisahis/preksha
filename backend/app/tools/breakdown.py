"""Monthly totals from observed INR expenses, including refunds received."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator
from app.categories import SpendingCategory, SpendingGroup
from app.services.financial_query import (
    AccountKind, Dimension, Measure, Ordering, PaymentChannel, FinancialQueryService, ReportRequest,
)


class MonthlyScope(BaseModel):
    tags: tuple[str, ...] = ()
    model_config = ConfigDict(extra="forbid")
    operation: Literal["list_months", "monthly_totals", "highest_month", "financial_report"]
    category: SpendingCategory | SpendingGroup | None = None
    measure: Measure | None = None
    dimension: Dimension | None = None
    ordering: Ordering | None = None
    payment_channel: PaymentChannel | None = None
    account_kind: AccountKind | None = None
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def ordered_dates(self):
        if (self.start_date is None) != (self.end_date is None):
            raise ValueError("Supply both date boundaries or use available history")
        if self.start_date and self.start_date > self.end_date:
            raise ValueError("Reversed date range")
        return self


class BreakdownRequest(MonthlyScope):
    account_ids: tuple[UUID, ...] | None = None


class MonthRow(BaseModel):
    month: date
    net_paise: int
    purchases: int


class Breakdown(BaseModel):
    rows: list[MonthRow]


class SpendingBreakdownTool:
    name = "spending_breakdown"
    description = "Find purchase months, monthly net totals, or the highest spending months across recorded history."
    input_schema = BreakdownRequest

    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def execute(self, arguments, context):
        spec = ReportRequest(dimension="month", ordering="group_asc", category=arguments.category,
                             start_date=arguments.start_date, end_date=arguments.end_date,
                             account_ids=arguments.account_ids)
        async with self.session_factory() as session:
            records = await FinancialQueryService(session).execute(
                spec, context.user_id, monthly_activity=True,
                purchases_only=arguments.operation in ("list_months", "highest_month"))
        rows = [MonthRow(month=date.fromisoformat(row.label + "-01"), net_paise=row.value,
                         purchases=row.purchases) for row in records]
        if rows and arguments.operation == "highest_month":
            highest = max(row.net_paise for row in rows)
            rows = [row for row in rows if row.net_paise == highest]
        return Breakdown(rows=rows)
