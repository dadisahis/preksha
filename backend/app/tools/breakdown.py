"""Monthly totals from observed INR expenses, including refunds received."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import Date, cast, func, select

from app.categories import SpendingCategory, SpendingGroup, resolve_categories
from app.models import Account, LedgerEntry


class MonthlyScope(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["list_months", "monthly_totals", "highest_month"]
    category: SpendingCategory | SpendingGroup | None = None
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
        signed = LedgerEntry.amount_paise
        month = cast(func.date_trunc("month", LedgerEntry.occurred_on), Date)
        purchases = func.count().filter(signed < 0)
        query = select(month.label("month"), (-func.sum(signed)).label("net_paise"),
                       purchases.label("purchases")).join(Account).where(
            Account.user_id == context.user_id, Account.currency_code == "INR",
            LedgerEntry.kind == "expense").group_by(month).order_by(month)
        if arguments.account_ids is not None:
            query = query.where(Account.id.in_(arguments.account_ids))
        if arguments.start_date:
            query = query.where(LedgerEntry.occurred_on.between(arguments.start_date, arguments.end_date))
        categories = resolve_categories(arguments.category)
        if categories is not None:
            query = query.where(LedgerEntry.category.in_(categories))
        if arguments.operation in ("list_months", "highest_month"):
            query = query.having(purchases > 0)
        async with self.session_factory() as session:
            rows = [MonthRow(**row) for row in (await session.execute(query)).mappings()]
        if rows and arguments.operation == "highest_month":
            highest = max(row.net_paise for row in rows)
            rows = [row for row in rows if row.net_paise == highest]
        return Breakdown(rows=rows)
