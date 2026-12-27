"""PostgreSQL integration of the approved pre-tagged spending-summary service."""
import asyncio
import json
import os
from datetime import date
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.models import LedgerEntry
from app.repositories.financial import FinancialRepository
from app.schemas.spending import SpendingSummaryRequest
from app.services.spending import SpendingSummaryService
from db import database_url, event_loop
from scripts.seed_data import DATASET, seed

pytestmark = pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test",
                               reason="Explicitly select the migrated PostgreSQL test database")


def test_pre_tagged_spending_against_postgres():
    async def check():
        engine = create_async_engine(database_url())
        spending_path = DATASET.with_name("spending_finances.json")
        fixture = json.loads(spending_path.read_text())
        mvp_fixture = json.loads(DATASET.read_text())
        user_id = UUID(fixture["users"][0]["id"])
        bank_id = UUID(fixture["accounts"][0]["id"])
        fd_id = UUID(fixture["accounts"][1]["id"])
        foreign_bank = UUID(mvp_fixture["scenarios"]["bank_account_id"])
        foreign_user = UUID(mvp_fixture["users"][0]["id"])

        def request(category="groceries", **overrides):
            fields = dict(category=category, start_date="2026-03-01", end_date="2026-03-31")
            fields.update(overrides)
            return SpendingSummaryRequest(**fields)

        try:
            async with AsyncSession(engine) as session:
                try:
                    await seed(session)
                    expected_count = sum(len(fixture[model]) for model in (
                        "users", "accounts", "planned_cash_flows", "account_balances", "ledger_entries"))
                    assert await seed(session, spending_path) == expected_count
                    assert await seed(session, spending_path) == expected_count
                    service = SpendingSummaryService(FinancialRepository(session))
                    groceries = await service.summarize(user_id, request())
                    assert (groceries.gross_spent_paise, groceries.refunds_paise,
                            groceries.net_spent_paise, groceries.transaction_count) == (
                                170000, 15000, 155000, 3)
                    assert {row.id for row in groceries.evidence} == {
                        UUID(row["id"]) for row in fixture["ledger_entries"] if row["category"] == "groceries"}

                    delivery = await service.summarize(user_id, request("food_delivery"))
                    assert (delivery.gross_spent_paise, delivery.refunds_paise,
                            delivery.net_spent_paise, delivery.transaction_count) == (
                                140000, 10000, 130000, 4)
                    assert (await service.summarize(user_id, request("food"))).net_spent_paise == 220000
                    assert (await service.summarize(user_id, request("transport"))).net_spent_paise == 158000
                    assert (await service.summarize(user_id, request("health"))).net_spent_paise == 130000

                    expense_rows = [row for row in fixture["ledger_entries"]
                                    if row["kind"] == "expense"
                                    and "2026-03-01" <= row["occurred_on"] <= "2026-03-31"]
                    total = await service.summarize(user_id, request(None))
                    expected_net = -sum(row["amount_paise"] for row in expense_rows)
                    assert total.category is None and total.resolved_categories is None
                    assert total.net_spent_paise == expected_net
                    assert total.transaction_count == len(expense_rows)
                    assert total.gross_spent_paise == -sum(
                        row["amount_paise"] for row in expense_rows if row["amount_paise"] < 0)
                    assert total.refunds_paise == sum(
                        row["amount_paise"] for row in expense_rows if row["amount_paise"] > 0)

                    # All dimensions must preserve the same scoped total, even for null labels.
                    from app.services.financial_query import GROUPS, FinancialQueryService, ReportRequest
                    queries = FinancialQueryService(session)
                    interval = dict(start_date="2026-03-01", end_date="2026-03-31")
                    for dimension in GROUPS:
                        rows = await queries.execute(ReportRequest(
                            dimension=dimension, ordering="group_asc", **interval), user_id)
                        assert sum(row.value for row in rows) == expected_net, dimension
                    income = sum(r["amount_paise"] for r in fixture["ledger_entries"]
                                 if r["kind"] == "income" and "2026-03-01" <= r["occurred_on"] <= "2026-03-31")
                    for measure, expected in {
                        "savings": income - expected_net, "income": income, "refunds": total.refunds_paise,
                        "gross_purchases": total.gross_spent_paise,
                        "purchase_count": sum(row["amount_paise"] < 0 for row in expense_rows),
                        "transaction_count": sum(r["kind"] in ("income", "expense")
                            and "2026-03-01" <= r["occurred_on"] <= "2026-03-31" for r in fixture["ledger_entries"]),
                    }.items():
                        rows = await queries.execute(ReportRequest(
                            dimension="month", measure=measure, **interval), user_id)
                        assert sum(row.value for row in rows) == expected, measure
                    upi = await queries.execute(ReportRequest(
                        dimension="category", payment_channel="upi", account_kind="bank", **interval), user_id)
                    assert sum(r.value for r in upi) == -sum(r["amount_paise"] for r in expense_rows
                        if r.get("payment_channel") == "upi" and r["account_id"] == str(bank_id))
                    assert not await queries.execute(ReportRequest(
                        dimension="total", account_ids=(foreign_bank,), **interval), user_id)

                    # Total spending includes untagged and other valid expense labels.
                    session.add_all([
                        LedgerEntry(id=uuid4(), account_id=bank_id, kind="expense",
                                    amount_paise=-123, category=None, occurred_on=date(2026, 3, 1)),
                        LedgerEntry(id=uuid4(), account_id=bank_id, kind="expense",
                                    amount_paise=-456, category="insurance", occurred_on=date(2026, 3, 1)),
                    ])
                    await session.flush()
                    total = await service.summarize(user_id, request(None))
                    assert total.net_spent_paise == expected_net + 579
                    assert {None, "insurance"}.issubset({entry.category for entry in total.evidence})
                    assert (await service.summarize(user_id, request())).net_spent_paise == 155000

                    scoped = await service.summarize(user_id, request(account_ids=[bank_id]))
                    assert scoped.net_spent_paise == groceries.net_spent_paise
                    assert scoped.account_ids == (bank_id,)
                    empty = await service.summarize(user_id, request(account_ids=[fd_id]))
                    assert empty.transaction_count == 0 and empty.net_spent_paise == 0
                    with pytest.raises(LookupError):
                        await service.summarize(user_id, request(account_ids=[foreign_bank]))
                    with pytest.raises(LookupError):
                        await service.summarize(uuid4(), request())
                    assert (await service.summarize(user_id, request(
                        start_date="2026-04-01", end_date="2026-04-30"))).transaction_count == 0

                    # Include exact start/end dates and keep refunds in their received period.
                    day_one = await service.summarize(user_id, request(
                        start_date="2026-03-01", end_date="2026-03-01"))
                    assert day_one.net_spent_paise == 105000
                    day_last = await service.summarize(user_id, request("food_delivery",
                        start_date="2026-03-31", end_date="2026-03-31"))
                    assert (day_last.net_spent_paise, day_last.transaction_count) == (50000, 2)

                    # Metadata cannot turn an income or transfer into expense.
                    for account, kind, amount, occurred_on in (
                        (bank_id, "transfer", -999999, date(2026, 3, 8)),
                        (bank_id, "income", 999999, date(2026, 3, 8)),
                        (bank_id, "expense", -999999, date(2026, 2, 28)),
                        (bank_id, "expense", -999999, date(2026, 4, 1)),
                        (foreign_bank, "expense", -999999, date(2026, 3, 8)),
                    ):
                        session.add(LedgerEntry(id=uuid4(), account_id=account,
                            kind=kind, amount_paise=amount, category="groceries", occurred_on=occurred_on))
                    await session.flush()
                    assert (await service.summarize(user_id, request())).net_spent_paise == 155000
                    assert (await service.summarize(foreign_user, request())).net_spent_paise == 999999
                    assert (await service.summarize(user_id, request(None))).net_spent_paise == expected_net + 579

                    # Evidence limits never truncate aggregate totals.
                    session.add_all([LedgerEntry(
                        id=uuid4(), account_id=bank_id, kind="expense", amount_paise=-1,
                        category="groceries", occurred_on=date(2026, 3, 21)) for _ in range(22)])
                    await session.flush()
                    large = await service.summarize(user_id, request())
                    assert large.transaction_count == 25
                    assert len(large.evidence) == 20
                    assert large.evidence_truncated
                    assert large.net_spent_paise == 155022

                    # A refund-only interval is reported as negative net spending.
                    refund = await service.summarize(user_id, request(
                        start_date="2026-03-14", end_date="2026-03-14"))
                    assert refund.gross_spent_paise == 0
                    assert refund.net_spent_paise == -15000

                    # Fixtures reconcile and remain pre-tagged.
                    total = sum(row["amount_paise"] for row in fixture["ledger_entries"] if row["account_id"] == str(bank_id))
                    opening, closing = [row["balance_paise"] for row in fixture["account_balances"]
                                        if row["account_id"] == str(bank_id)]
                    assert opening + total == closing
                    assert (await session.scalar(select(LedgerEntry.id).where(
                        LedgerEntry.account_id == bank_id, LedgerEntry.category == "medicine"))) is not None
                finally:
                    await session.rollback()
        finally:
            await engine.dispose()

    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
