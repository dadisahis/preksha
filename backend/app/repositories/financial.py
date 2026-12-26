"""Scoped asynchronous queries for basic financial information."""
from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dates import DateQuery, resolve_period
from app.models import Account, AccountBalance, LedgerEntry, PlannedCashFlow, User
from app.schemas.financial import AccountRead, BalanceRead, ListFilters, OverviewRead, PlannedCashFlowRead


class FinancialRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def users(self, limit: int, offset: int):
        return (await self.session.scalars(
            select(User).order_by(User.display_name, User.id).limit(limit).offset(offset))).all()

    async def user(self, user_id: UUID):
        return await self.session.get(User, user_id)

    async def account(self, user_id: UUID, account_id: UUID):
        return await self.session.scalar(select(Account).where(
            Account.id == account_id, Account.user_id == user_id))

    async def accounts(self, user_id: UUID, as_of: date | None = None):
        latest = select(AccountBalance.id).where(
            AccountBalance.account_id == Account.id).correlate(Account)
        if as_of:
            latest = latest.where(AccountBalance.as_of <= as_of)
        latest = latest.order_by(AccountBalance.as_of.desc()).limit(1).scalar_subquery()
        rows = await self.session.execute(select(Account, AccountBalance).outerjoin(
            AccountBalance, AccountBalance.id == latest).where(Account.user_id == user_id)
            .order_by(Account.name, Account.id))
        return [AccountRead.model_validate(account).model_copy(update={"latest_balance": BalanceRead.model_validate(balance) if balance else None})
                for account, balance in rows]

    async def balances(self, account_id: UUID, filters: ListFilters):
        statement = select(AccountBalance).where(AccountBalance.account_id == account_id)
        statement = self._dated(statement, AccountBalance.as_of, filters)
        return (await self.session.scalars(statement.order_by(
            AccountBalance.as_of.desc(), AccountBalance.id).limit(filters.limit).offset(filters.offset))).all()

    async def transactions(self, user_id: UUID, filters: ListFilters):
        statement = select(LedgerEntry).join(Account).where(Account.user_id == user_id)
        if filters.account_id:
            statement = statement.where(LedgerEntry.account_id == filters.account_id)
        statement = self._dated(statement, LedgerEntry.occurred_on, filters)
        return (await self.session.scalars(statement.order_by(
            LedgerEntry.occurred_on.desc(), LedgerEntry.id).limit(filters.limit).offset(filters.offset))).all()

    @staticmethod
    def _dated(statement, column, filters: ListFilters):
        if filters.start_date:
            statement = statement.where(column >= filters.start_date)
        if filters.end_date:
            statement = statement.where(column <= filters.end_date)
        if filters.as_of:
            statement = statement.where(column <= filters.as_of)
        return statement

    async def planned_cash_flows(self, user_id: UUID, filters: ListFilters, *, paginate=True, currency_code=None):
        settled = select(func.coalesce(func.sum(LedgerEntry.amount_paise), 0)).where(
            LedgerEntry.planned_cash_flow_id == PlannedCashFlow.id).correlate(PlannedCashFlow)
        if filters.as_of:
            settled = settled.where(LedgerEntry.occurred_on <= filters.as_of)
        settled = settled.scalar_subquery()
        statement = select(PlannedCashFlow, settled).join(Account).where(Account.user_id == user_id)
        if filters.account_id:
            statement = statement.where(PlannedCashFlow.account_id == filters.account_id)
        # as_of limits settlements, while scheduled dates use the explicit range.
        if filters.start_date:
            statement = statement.where(PlannedCashFlow.scheduled_date >= filters.start_date)
        if filters.end_date:
            statement = statement.where(PlannedCashFlow.scheduled_date <= filters.end_date)
        if currency_code:
            statement = statement.where(Account.currency_code == currency_code)
        statement = statement.order_by(PlannedCashFlow.scheduled_date, PlannedCashFlow.id)
        if paginate:
            statement = statement.limit(filters.limit).offset(filters.offset)
        rows = await self.session.execute(statement)
        result = []
        for planned, signed_settled in rows:
            amount = int(signed_settled) if planned.direction == "inflow" else -int(signed_settled)
            result.append(PlannedCashFlowRead(
                **{name: getattr(planned, name) for name in (
                    "id", "account_id", "direction", "amount_paise", "scheduled_date",
                    "description", "category", "is_essential", "allows_reduction", "allows_postponement")},
                settled_amount_paise=amount,
                remaining_amount_paise=max(0, planned.amount_paise - amount),
            ))
        return result

    async def overview(self, user_id: UUID, as_of: date):
        accounts = await self.accounts(user_id, as_of)
        cash_accounts = [account for account in accounts if account.kind in ("bank", "cash")]
        complete = bool(cash_accounts) and all(
            account.currency_code == "INR" and account.latest_balance is not None for account in cash_accounts)
        available = sum(account.latest_balance.balance_paise for account in cash_accounts) if complete else None
        period_start, period_end = resolve_period(DateQuery(period="last_month"), as_of)
        signed = LedgerEntry.amount_paise
        row = (await self.session.execute(select(
            func.coalesce(func.sum(case((LedgerEntry.kind == "income", signed), else_=0)), 0),
            func.coalesce(func.sum(case((LedgerEntry.kind == "expense", -signed), else_=0)), 0),
            func.coalesce(func.sum(case((signed > 0, signed), else_=0)), 0),
            func.coalesce(func.sum(case((signed < 0, -signed), else_=0)), 0),
        ).join(Account).where(
            Account.user_id == user_id, Account.kind.in_(("bank", "cash")),
            Account.currency_code == "INR", LedgerEntry.occurred_on >= period_start,
            LedgerEntry.occurred_on <= period_end))).one()
        # Summary uses the full upcoming period, independently of list pagination.
        filters = ListFilters(start_date=as_of, end_date=as_of + timedelta(days=29),
                              as_of=as_of, limit=1000)
        upcoming = await self.planned_cash_flows(user_id, filters, paginate=False, currency_code="INR")
        return OverviewRead(
            as_of=as_of, currency_code="INR", available_balance_paise=available,
            balance_data_complete=complete, period_start=period_start, period_end=period_end,
            income_paise=int(row[0]), spending_paise=int(row[1]),
            cash_inflow_paise=int(row[2]), cash_outflow_paise=int(row[3]),
            net_cash_flow_paise=int(row[2] - row[3]),
            upcoming_outflow_paise=sum(item.remaining_amount_paise for item in upcoming if item.direction == "outflow"),
            upcoming=upcoming,
        )

    async def spending_accounts(self, user_id: UUID, account_ids: tuple[UUID, ...] | None):
        statement = select(Account).where(Account.user_id == user_id)
        if account_ids is not None:
            statement = statement.where(Account.id.in_(account_ids))
        return (await self.session.scalars(statement.order_by(Account.id))).all()

    async def spending_rows(self, user_id, account_ids, categories, start_date, end_date):
        """Window totals cover every match; evidence is capped at twenty rows."""
        signed = LedgerEntry.amount_paise
        statement = select(
            LedgerEntry.id, LedgerEntry.account_id, LedgerEntry.occurred_on,
            LedgerEntry.category, signed,
            func.sum(case((signed < 0, -signed), else_=0)).over().label("gross_spent_paise"),
            func.sum(case((signed > 0, signed), else_=0)).over().label("refunds_paise"),
            func.count().over().label("transaction_count"),
        ).join(Account).where(
            Account.user_id == user_id, Account.id.in_(account_ids),
            LedgerEntry.kind == "expense",
            LedgerEntry.occurred_on >= start_date, LedgerEntry.occurred_on <= end_date,
        ).order_by(LedgerEntry.occurred_on, LedgerEntry.id).limit(20)
        if categories is not None:
            statement = statement.where(LedgerEntry.category.in_(categories))
        return (await self.session.execute(statement)).mappings().all()
