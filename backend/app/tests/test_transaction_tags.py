from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from app.schemas.transactions import TagCreate, TagRead
from app.services.transactions import TransactionManagementService


def test_tag_description_is_optional_and_trimmed():
    assert TagCreate(name=" client-work ").description is None
    tag = TagCreate(name=" client-work ", description="  Freelance client expenses  ")
    assert tag.name == "client-work"
    assert tag.description == "Freelance client expenses"
    assert TagCreate(name="client-work", description="  ").description is None


@pytest.mark.asyncio
async def test_create_tag_persists_optional_description():
    session = SimpleNamespace(
        scalar=AsyncMock(return_value=None),
        add=Mock(),
        commit=AsyncMock(),
        refresh=AsyncMock(),
    )
    service = TransactionManagementService(session)

    created = await service.create_tag(
        uuid4(),
        TagCreate(name="client-work", description="Freelance client expenses"),
    )

    assert created.name == "client-work"
    assert created.description == "Freelance client expenses"
    session.add.assert_called_once_with(created)
    session.commit.assert_awaited_once()
    session.refresh.assert_awaited_once_with(created)


@pytest.mark.asyncio
async def test_duplicate_tag_saves_a_supplied_description():
    existing = SimpleNamespace(name="client-work", description=None)
    session = SimpleNamespace(
        scalar=AsyncMock(return_value=existing),
        add=Mock(),
        commit=AsyncMock(),
        refresh=AsyncMock(),
    )
    service = TransactionManagementService(session)

    returned = await service.create_tag(
        uuid4(),
        TagCreate(name="CLIENT-WORK", description="Freelance client expenses"),
    )

    assert returned is existing
    assert existing.description == "Freelance client expenses"
    session.add.assert_not_called()
    session.commit.assert_awaited_once()
    session.refresh.assert_awaited_once_with(existing)


def test_tag_read_includes_nullable_description():
    tag = TagRead(id=uuid4(), name="client-work", description=None)
    assert tag.description is None
