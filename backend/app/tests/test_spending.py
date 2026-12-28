from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.categories import SpendingCategory, SpendingGroup, resolve_categories
from app.schemas.spending import SpendingSummaryRequest
from app.services.spending import SpendingSummaryService


def request(**overrides):
    values = dict(category="groceries", start_date="2027-03-01", end_date="2027-03-31")
    values.update(overrides)
    return SpendingSummaryRequest(**values)


@pytest.mark.parametrize("values", [
    {"category": "unknown"},
    {"end_date": "2027-02-28"},
    {"account_ids": []},
    {"account_ids": [str(UUID(int=1)), str(UUID(int=1))]},
    {"currency_code": "USD"},
])
def test_spending_contract_rejects_invalid_input(values):
    with pytest.raises(ValidationError):
        request(**values)


def test_group_expansion_uses_fixed_catalogue():
    assert resolve_categories(SpendingCategory.GROCERIES) == (SpendingCategory.GROCERIES,)
    assert resolve_categories(SpendingGroup.FOOD) == (
        SpendingCategory.FOOD_DELIVERY, SpendingCategory.DINING_OUT)
    assert set(resolve_categories(SpendingGroup.TRANSPORT)) == {
        SpendingCategory.CABS, SpendingCategory.METRO, SpendingCategory.BUS, SpendingCategory.FUEL}


@pytest.mark.asyncio
async def test_empty_result_and_scope_are_explicit():
    repo = SimpleNamespace(
        user=AsyncMock(return_value=object()),
        spending_accounts=AsyncMock(return_value=[SimpleNamespace(id=UUID(int=2), currency_code="INR")]),
        spending_rows=AsyncMock(return_value=[]),
    )
    result = await SpendingSummaryService(repo).summarize(UUID(int=1), request())
    assert result.net_spent_paise == 0
    assert result.transaction_count == 0
    assert result.evidence == ()
    assert result.account_ids == (UUID(int=2),)
    repo.spending_rows.assert_awaited_once_with(
        UUID(int=1), (UUID(int=2),), (SpendingCategory.GROCERIES,),
        date(2027, 3, 1), date(2027, 3, 31))


@pytest.mark.asyncio
async def test_unknown_user_and_foreign_account_fail_before_query():
    repo = SimpleNamespace(
        user=AsyncMock(return_value=None),
        spending_accounts=AsyncMock(return_value=[]),
        spending_rows=AsyncMock(),
    )
    service = SpendingSummaryService(repo)
    with pytest.raises(LookupError, match="User"):
        await service.summarize(UUID(int=1), request())
    repo.user.return_value = object()
    with pytest.raises(LookupError, match="Account"):
        await service.summarize(UUID(int=1), request(account_ids=[UUID(int=2)]))
    repo.spending_rows.assert_not_awaited()


@pytest.mark.asyncio
async def test_explicit_foreign_currency_account_is_rejected():
    repo = SimpleNamespace(
        user=AsyncMock(return_value=object()),
        spending_accounts=AsyncMock(return_value=[SimpleNamespace(id=UUID(int=2), currency_code="USD")]),
        spending_rows=AsyncMock(),
    )
    with pytest.raises(ValueError, match="currency"):
        await SpendingSummaryService(repo).summarize(
            UUID(int=1), request(account_ids=[UUID(int=2)]))
    repo.spending_rows.assert_not_awaited()

def test_dataset_labels_and_contact_addresses():
    import json
    from pathlib import Path

    directory = Path(__file__).resolve().parents[2] / "data"
    for name in ("mvp_finances.json", "spending_finances.json"):
        data = json.loads((directory / name).read_text())
        visible = json.dumps(data).lower()
        assert "demo" not in visible
        assert "synthetic" not in visible
        assert all(user["email"].endswith("@example.com") for user in data["users"])


def test_null_category_means_no_category_filter():
    assert request(category=None).category is None
    assert resolve_categories(None) is None


@pytest.mark.asyncio
async def test_total_spending_preserves_scope_without_category_filter():
    repo = SimpleNamespace(
        user=AsyncMock(return_value=object()),
        spending_accounts=AsyncMock(return_value=[SimpleNamespace(id=UUID(int=2), currency_code="INR")]),
        spending_rows=AsyncMock(return_value=[]),
    )
    result = await SpendingSummaryService(repo).summarize(UUID(int=1), request(category=None))
    assert result.category is None
    assert result.resolved_categories is None
    repo.spending_rows.assert_awaited_once_with(
        UUID(int=1), (UUID(int=2),), None, date(2027, 3, 1), date(2027, 3, 31))
