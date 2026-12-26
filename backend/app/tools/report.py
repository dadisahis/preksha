"""Compile the spending semantic model to scoped PostgreSQL SELECT statements."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import case, func, select
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql import Select

from app.categories import SpendingCategory, SpendingGroup, resolve_categories
from app.models import Account, LedgerEntry

Measure = Literal["net_spending", "gross_purchases", "refunds", "purchase_count"]
Dimension = Literal["category", "month", "payment_channel"]
Ordering = Literal["value_desc", "value_asc", "group_asc"]


class ReportSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    measure: Measure = "net_spending"
    dimension: Dimension
    ordering: Ordering = "value_desc"
    category: SpendingCategory | SpendingGroup | None = None


class ReportRequest(ReportSpec):
    start_date: date | None = None
    end_date: date | None = None
    account_ids: tuple[UUID, ...] | None = None

    @model_validator(mode="after")
    def validate_interval(self):
        if (self.start_date is None) != (self.end_date is None) or (
            self.start_date and self.start_date > self.end_date
        ):
            raise ValueError("Use available history or a complete ordered interval")
        return self


class ReportRow(BaseModel):
    label: str
    value: int


class ReportResult(BaseModel):
    spec: ReportSpec
    rows: list[ReportRow]
    total: int
    first_record: date | None
    last_record: date | None
    unit: Literal["INR_paise", "count"]


def compile_report(spec: ReportRequest, user_id: UUID) -> Select:
    amount = LedgerEntry.amount_paise
    measures = {
        "net_spending": -func.sum(amount),
        "gross_purchases": func.sum(case((amount < 0, -amount), else_=0)),
        "refunds": func.sum(case((amount > 0, amount), else_=0)),
        "purchase_count": func.count().filter(amount < 0),
    }
    dimensions = {
        "month": func.to_char(LedgerEntry.occurred_on, "YYYY-MM"),
        "category": func.coalesce(LedgerEntry.category, "uncategorized"),
        "payment_channel": func.coalesce(LedgerEntry.payment_channel, "unspecified"),
    }
    group = dimensions[spec.dimension]
    value = measures[spec.measure]
    statement = select(group.label("label"), value.label("value"),
        func.min(LedgerEntry.occurred_on).label("first_record"),
        func.max(LedgerEntry.occurred_on).label("last_record")).join(Account).where(
            Account.user_id == user_id, Account.currency_code == "INR", LedgerEntry.kind == "expense")
    if spec.account_ids is not None:
        statement = statement.where(Account.id.in_(spec.account_ids))
    if spec.start_date:
        statement = statement.where(LedgerEntry.occurred_on.between(spec.start_date, spec.end_date))
    categories = resolve_categories(spec.category)
    if categories is not None:
        statement = statement.where(LedgerEntry.category.in_(categories))
    statement = statement.group_by(group)
    if spec.ordering == "value_desc":
        statement = statement.order_by(value.desc())
    elif spec.ordering == "value_asc":
        statement = statement.order_by(value.asc())
    return statement.order_by(group)


def validate_report_sql(statement: Select, spec: ReportRequest, user_id: UUID):
    """Accept only the SQL and bindings permitted by this spec and trusted scope."""
    if not isinstance(statement, Select):
        raise ValueError("Reports require a SELECT")
    dialect = postgresql.dialect()
    actual = statement.compile(dialect=dialect)
    expected = compile_report(spec, user_id).compile(dialect=dialect)
    if str(actual) != str(expected) or actual.params != expected.params:
        raise ValueError("Report SQL differs from the authorized report")


class ReportTool:
    name = "financial_report"
    description = "Aggregate expenses by category, month or payment channel, using net, gross, refund or count measures."
    input_schema = ReportRequest

    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def execute(self, arguments, context):
        query = compile_report(arguments, context.user_id)
        validate_report_sql(query, arguments, context.user_id)
        async with self.session_factory() as session:
            records = (await session.execute(query)).mappings().all()
        rows = [ReportRow(label=row.label, value=row.value) for row in records]
        return ReportResult(spec=ReportSpec(**arguments.model_dump(include=set(ReportSpec.model_fields))),
            rows=rows, total=sum(row.value for row in rows),
            first_record=min((row.first_record for row in records), default=None),
            last_record=max((row.last_record for row in records), default=None),
            unit="count" if arguments.measure == "purchase_count" else "INR_paise")
