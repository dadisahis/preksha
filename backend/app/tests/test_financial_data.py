"""Opt-in PostgreSQL checks. Run with PREKSHA_DB=preksha_test."""
import asyncio
import os
from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.models import Account, LedgerEntry, PlannedCashFlow, User
from db import database_url, event_loop
from scripts.seed_demo import seed

pytestmark = pytest.mark.skipif(
    os.getenv("PREKSHA_DB") != "preksha_test",
    reason="Set PREKSHA_DB=preksha_test and migrate that database for integration checks",
)


def test_financial_seed_and_database_constraints():
    async def check():
        engine = create_async_engine(database_url())
        try:
            async with AsyncSession(engine) as session:
                try:
                    assert await seed(session) == 21
                    assert await seed(session) == 21
                    fee = await session.scalar(select(PlannedCashFlow).where(
                        PlannedCashFlow.category == "education",
                        PlannedCashFlow.scheduled_date == date(2027, 3, 8)))
                    assert fee is not None
                    loan = await session.scalar(select(Account).where(
                        Account.user_id == (await session.get(Account, fee.account_id)).user_id,
                        Account.kind == "loan"))
                    assert loan is not None
                    with pytest.raises(IntegrityError):
                        async with session.begin_nested():
                            session.add(LedgerEntry(
                                id=uuid4(), account_id=loan.id, occurred_on=fee.scheduled_date,
                                amount_paise=-100, kind="expense",
                                planned_cash_flow_id=fee.id))
                            await session.flush()
                    with pytest.raises(IntegrityError):
                        async with session.begin_nested():
                            session.add(LedgerEntry(
                                id=uuid4(), account_id=fee.account_id,
                                occurred_on=fee.scheduled_date, amount_paise=-100,
                                kind="expense", payment_channel="invalid_channel"))
                            await session.flush()
                    with pytest.raises(IntegrityError):
                        async with session.begin_nested():
                            session.add(PlannedCashFlow(
                                id=uuid4(), account_id=fee.account_id, direction="outflow",
                                scheduled_date=fee.scheduled_date, amount_paise=0,
                                description="Invalid fixture"))
                            await session.flush()
                    user = await session.get(User, (await session.get(Account, fee.account_id)).user_id)
                    user.display_name = "Conflicting existing fixture"
                    await session.flush()
                    with pytest.raises(ValueError, match="differs from fixture"):
                        await seed(session)
                finally:
                    await session.rollback()
        finally:
            await engine.dispose()
    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
