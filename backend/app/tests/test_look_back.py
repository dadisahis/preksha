import asyncio
import json
import os
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.repositories.financial import FinancialRepository
from app.schemas.look_back import LookBackRequest, ObservedEntry
from app.services.look_back import LookBackService, reduce_purchases
from db import database_url, event_loop
from scripts.seed_data import DATASET, seed

BANK, CARD = UUID(int=1), UUID(int=2)


def request(**overrides):
    return LookBackRequest(**{
        "account_ids": (BANK, CARD), "replay_account_id": BANK, "percentage": 30,
        "category": "food_delivery", "start_date": "2026-03-01", "end_date": "2026-03-31",
        **overrides,
    })


def row(index, amount, **overrides):
    return ObservedEntry(**{
        "id": UUID(int=index), "account_id": BANK, "occurred_on": "2026-03-01",
        "kind": "expense", "category": "food_delivery", "amount_paise": amount, **overrides,
    })


@pytest.mark.parametrize("override", [
    {"percentage": 0}, {"percentage": 101}, {"percentage": True}, {"percentage": 0.5},
    {"account_ids": [BANK, BANK]}, {"account_ids": [CARD]}, {"category": "rent"},
    {"start_date": "2026-04-01"}, {"start_date": "2024-01-01"},
])
def test_invalid_input(override):
    with pytest.raises(ValueError):
        request(**override)


def test_zero_amount_is_invalid_for_observed_entries():
    with pytest.raises(ValueError, match="nonzero"):
        row(1, 0)


def test_cumulative_rounding_is_exact_and_stable():
    rows = tuple(row(i, -1) for i in range(5))
    impact = reduce_purchases(request(percentage=50), BANK, rows)
    assert impact.reduction_paise == 3
    assert sum(c.original_paise - c.hypothetical_paise for c in impact.changes) == 3
    assert all(c.hypothetical_paise >= 0 for c in impact.changes)
    assert impact == reduce_purchases(request(percentage=50), BANK, rows[::-1])


def test_protected_purchase_stays_in_total_and_caps_reduction():
    result = reduce_purchases(request(percentage=100), BANK, (
        row(1, -100, protected=True), row(2, -60), row(3, 40),
        row(4, -500, category="rent"), row(5, -500, kind="transfer"),
    ))
    assert (result.purchases_paise, result.refunds_paise, result.protected_paise) == (160, 40, 100)
    assert result.hypothetical_net_paise == 60
    assert [change.entry_id for change in result.changes] == [UUID(int=2)]


@pytest.mark.parametrize("entries", [(), (row(1, 60),), (row(1, -30), row(2, 50))])
def test_no_positive_net(entries):
    impact = reduce_purchases(request(), BANK, entries)
    assert impact.reduction_paise == 0 and not impact.changes


def repository(opening=90, closing=30):
    def accounts(day, value):
        balance = SimpleNamespace(as_of=day, balance_paise=value) if value is not None else None
        return [SimpleNamespace(id=BANK, kind="bank", currency_code="INR", latest_balance=balance),
                SimpleNamespace(id=CARD, kind="credit_card", currency_code="INR", latest_balance=None)]
    return SimpleNamespace(
        accounts=AsyncMock(side_effect=[accounts(date(2026,2,28), opening), accounts(date(2026,3,31), closing)]),
        look_back_entries=AsyncMock(return_value=(
            row(1, -120), row(2, 20, occurred_on="2026-03-02"),
            row(3, 40, kind="transfer", occurred_on="2026-03-03"),
            row(4, -300, account_id=CARD),
        )),
    )


@pytest.mark.asyncio
async def test_separate_card_reduction_and_daily_cash_recovery():
    result = await LookBackService(repository()).run(UUID(int=10), request())
    assert (result.actual_net_paise, result.reduction_paise) == (400, 120)
    assert result.replay.ending_balance_difference_paise == 30
    gap, = result.replay.baseline.gaps
    assert (gap.duration_days, gap.peak_shortfall_paise, gap.recovery_date) == (2, 30, date(2026,3,3))
    assert not result.replay.scenario.gaps
    assert sum(day.income_paise for day in result.replay.baseline.days) == 0
    assert result.replay.baseline.days[1].other_net_paise == 20
    assert result.replay.scenario.days[-1].closing_balance_paise == 60


@pytest.mark.asyncio
@pytest.mark.parametrize("opening,closing", [(None, 30), (-10, 30), (90, 31)])
async def test_unverified_balance_keeps_expense_result_only(opening, closing):
    result = await LookBackService(repository(opening, closing)).run(UUID(int=10), request())
    assert result.replay is None and result.reduction_paise == 120


@pytest.mark.asyncio
async def test_bad_scope_never_loads_entries():
    for req, error in [(request(replay_account_id=CARD), ValueError),
                       (request(account_ids=[BANK, UUID(int=7)]), LookupError),
                       (request(end_date="2026-04-02"), ValueError)]:
        repo = repository()
        with pytest.raises(error):
            await LookBackService(repo).run(UUID(int=10), req, as_of=date(2026,4,1))
        repo.look_back_entries.assert_not_awaited()


@pytest.mark.skipif(os.getenv("PREKSHA_DB") != "preksha_test", reason="Requires isolated PostgreSQL")
def test_postgres_replay_reconciles_and_never_writes_history():
    async def check():
        engine = create_async_engine(database_url())
        path = DATASET.with_name("spending_finances.json")
        data = json.loads(path.read_bytes())
        user = UUID(data["users"][0]["id"])
        account = UUID(data["accounts"][0]["id"])
        try:
            async with AsyncSession(engine) as session:
                await seed(session, path)
                repo = FinancialRepository(session)
                service = LookBackService(repo)
                req = request(account_ids=[account], replay_account_id=account)
                before = await repo.look_back_entries(user, req)
                with pytest.raises(LookupError):
                    await service.run(UUID(int=10), req)
                result = await service.run(user, req)
                assert result.actual_net_paise == 130000
                assert result.hypothetical_net_paise == 91000
                assert result.reduction_paise == 39000
                assert len(result.accounts[0].changes) == 3
                assert result.replay.baseline.days[-1].closing_balance_paise == 21817000
                assert result.replay.scenario.days[-1].closing_balance_paise == 21856000
                assert not session.dirty
                assert await repo.look_back_entries(user, req) == before
                await session.rollback()
        finally:
            await engine.dispose()

    with asyncio.Runner(loop_factory=event_loop) as runner:
        runner.run(check())
