"""Compile the approved financial vocabulary to user-scoped PostgreSQL reads."""
from dataclasses import dataclass
from datetime import date
from typing import Literal, get_args
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import case, func, literal, select
from sqlalchemy.dialects import postgresql
from sqlalchemy.sql import Select

from app.categories import SpendingCategory, SpendingGroup, resolve_categories
from app.models import Account, LedgerEntry, LedgerEntryTag

Ordering = Literal["value_desc", "value_asc", "group_asc"]
Unit = Literal["INR_paise", "count"]
Granularity = Literal["day", "week", "month", "quarter", "year"]
PaymentChannel = Literal["upi", "card", "neft", "imps", "rtgs", "cash", "atm", "auto_debit", "internal_transfer", "other"]
AccountKind = Literal["cash", "bank", "demat", "provident_fund", "fixed_deposit", "credit_card", "loan"]


@dataclass(frozen=True)
class Metric:
    meaning: str
    kinds: tuple[str, ...]
    expression: object
    unit: Unit = "INR_paise"


@dataclass(frozen=True)
class Group:
    meaning: str
    expression: object


amount = LedgerEntry.amount_paise
day = LedgerEntry.occurred_on
expenses = ("expense",)
METRICS = {
    "net_spending": Metric("Purchases less refunds", expenses, -func.sum(amount)),
    "gross_purchases": Metric("Purchases before refunds", expenses,
                              func.sum(case((amount < 0, -amount), else_=0))),
    "refunds": Metric("Positive expense reversals", expenses,
                      func.sum(case((amount > 0, amount), else_=0))),
    "purchase_count": Metric("Number of purchases excluding refunds", expenses,
                             func.count().filter(amount < 0), "count"),
    "transaction_count": Metric("Number of income and expense entries including refunds",
                                ("income", "expense"), func.count(), "count"),
    "income": Metric("Recorded net income", ("income",), func.sum(amount)),
    "savings": Metric("Income minus net spending, excluding transfers and adjustments",
                      ("income", "expense"), func.sum(amount)),
}
GROUPS = {
    "total": Group("Single aggregate without grouping", literal("Total")),
    "day": Group("Calendar day", func.to_char(day, "YYYY-MM-DD")),
    "week": Group("ISO week starting Monday", func.to_char(day, 'IYYY-"W"IW')),
    "month": Group("Calendar month", func.to_char(day, "YYYY-MM")),
    "quarter": Group("Calendar quarter", func.to_char(day, 'YYYY-"Q"Q')),
    "year": Group("Calendar year", func.to_char(day, "YYYY")),
    "category": Group("Pre-tagged transaction category", func.coalesce(LedgerEntry.category, "uncategorized")),
    "payment_channel": Group("Payment method such as UPI or card",
                             func.coalesce(LedgerEntry.payment_channel, "unspecified")),
    "account": Group("Account name", Account.name),
    "account_kind": Group("Type of account", Account.kind),
    "institution": Group("Financial institution", func.coalesce(Account.institution_name, "unspecified")),
    "counterparty": Group("Merchant or other transaction counterparty",
                          func.coalesce(LedgerEntry.counterparty_name, "unspecified")),
}
Measure = Literal[*METRICS.keys()]
Dimension = Literal[*GROUPS.keys()]

# Only documented columns can participate. Never forward user data or internal identifiers.
COLUMNS = {
    LedgerEntry.account_id: ("join", "Owning account"),
    LedgerEntry.occurred_on: ("time", "Observed transaction date, inclusive bounds"),
    LedgerEntry.amount_paise: ("measure", "Signed change in integer paise, negative for purchases"),
    LedgerEntry.kind: ("metric_filter", "Income, expense, transfer or adjustment"),
    LedgerEntry.category: ("dimension/filter", "Assigned category"),
    LedgerEntry.payment_channel: ("dimension/filter", "Payment method"),
    LedgerEntry.counterparty_name: ("dimension", "Merchant or counterparty"),
    Account.id: ("join", "Account key"),
    Account.user_id: ("scope", "Server-enforced owner"),
    Account.currency_code: ("scope", "Only INR"),
    Account.name: ("dimension", "Account label"),
    Account.kind: ("dimension/filter", "Account type"),
    Account.institution_name: ("dimension", "Institution"),
}


def query_catalogue():
    return {
        "source": "Observed ledger_entries joined to accounts on account_id = accounts.id",
        "columns": {f"{col.class_.__tablename__}.{col.key}": {
            "role": role, "meaning": meaning, "type": str(col.type)}
            for col, (role, meaning) in COLUMNS.items()},
        "measures": {key: {"meaning": m.meaning, "unit": m.unit, "kinds": m.kinds}
                     for key, m in METRICS.items()},
        "dimensions": {key: group.meaning for key, group in GROUPS.items()},
        "filters": {"payment_channel": get_args(PaymentChannel), "account_kind": get_args(AccountKind),
                    "category": "Expense tags and groups in context"},
    }


class ReportSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    measure: Measure = "net_spending"
    dimension: Dimension
    ordering: Ordering = "value_desc"
    category: SpendingCategory | SpendingGroup | None = None
    payment_channel: PaymentChannel | None = None
    account_kind: AccountKind | None = None

    @model_validator(mode="after")
    def compatible(self):
        if self.category and METRICS[self.measure].kinds != expenses:
            raise ValueError("Expense category filters require an expense measure")
        if self.measure == "savings" and (self.dimension not in (*get_args(Granularity), "total")
                                          or self.payment_channel):
            raise ValueError("Savings requires a time dimension or total and all payment channels")
        return self


class ReportRequest(ReportSpec):
    start_date: date | None = None
    end_date: date | None = None
    account_ids: tuple[UUID, ...] | None = None
    tag_ids: tuple[UUID, ...] | None = None

    @model_validator(mode="after")
    def validate_interval(self):
        if (self.start_date is None) != (self.end_date is None) or (
            self.start_date and self.start_date > self.end_date
        ):
            raise ValueError("Use available history or a complete ordered interval")
        return self


class FinancialQueryService:
    """One compiler for grouped results, purchase-month activity and bounded evidence."""

    def __init__(self, session):
        self.session = session

    @staticmethod
    def compile(spec: ReportRequest, user_id: UUID, *, evidence=False, purchases_only=False,
                monthly_activity=False, categories=None) -> Select:
        metric = METRICS[spec.measure]
        if evidence:
            if spec.measure != "net_spending" or spec.dimension != "total":
                raise ValueError("Evidence requires a spending total")
            # Compute windows before limiting the preview.
            statement = select(
                LedgerEntry.id, LedgerEntry.account_id, day, LedgerEntry.category, amount,
                METRICS["gross_purchases"].expression.over().label("gross_spent_paise"),
                METRICS["refunds"].expression.over().label("refunds_paise"),
                func.count().over().label("transaction_count"),
            ).order_by(day, LedgerEntry.id).limit(20)
        else:
            group = GROUPS[spec.dimension].expression
            statement = select(group.label("label"), metric.expression.label("value"),
                               func.min(day).label("first_record"), func.max(day).label("last_record"))
            if monthly_activity:
                purchases = METRICS["purchase_count"].expression
                statement = statement.add_columns(purchases.label("purchases"))
                if purchases_only:
                    statement = statement.having(purchases > 0)
            if spec.dimension == "total":
                statement = statement.having(func.count() > 0)
            else:
                statement = statement.group_by(group)
                if spec.ordering == "value_desc":
                    statement = statement.order_by(metric.expression.desc())
                elif spec.ordering == "value_asc":
                    statement = statement.order_by(metric.expression.asc())
                statement = statement.order_by(group)
        statement = statement.select_from(LedgerEntry).join(Account, LedgerEntry.account_id == Account.id).where(
            Account.user_id == user_id, Account.currency_code == "INR", LedgerEntry.kind.in_(metric.kinds))
        if spec.account_ids is not None:
            statement = statement.where(Account.id.in_(spec.account_ids))
        if spec.tag_ids is not None:
            # A subquery counts an entry once, even when it carries several of the tags.
            statement = statement.where(LedgerEntry.id.in_(
                select(LedgerEntryTag.ledger_entry_id).where(LedgerEntryTag.tag_id.in_(spec.tag_ids))))
        if spec.start_date:
            statement = statement.where(day.between(spec.start_date, spec.end_date))
        if spec.category:
            categories = resolve_categories(spec.category)
        if categories is not None:
            statement = statement.where(LedgerEntry.category.in_(categories))
        if spec.payment_channel:
            statement = statement.where(LedgerEntry.payment_channel == spec.payment_channel)
        if spec.account_kind:
            statement = statement.where(Account.kind == spec.account_kind)
        return statement

    async def execute(self, spec: ReportRequest, user_id: UUID, **options):
        statement = self.compile(spec, user_id, **options)
        validate_report_sql(statement, spec, user_id, **options)
        return (await self.session.execute(statement)).mappings().all()


def compile_report(spec: ReportRequest, user_id: UUID) -> Select:
    return FinancialQueryService.compile(spec, user_id)


def validate_report_sql(statement: Select, spec: ReportRequest, user_id: UUID, **options):
    """Reject any change to the approved SELECT or its bound values."""
    if not isinstance(statement, Select):
        raise ValueError("Reports require a SELECT")
    dialect = postgresql.dialect()
    actual = statement.compile(dialect=dialect)
    expected = FinancialQueryService.compile(spec, user_id, **options).compile(dialect=dialect)
    if str(actual) != str(expected) or actual.params != expected.params:
        raise ValueError("Report SQL differs from the authorized report")
