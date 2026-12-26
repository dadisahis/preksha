"""Read-only endpoints for the financial application."""
from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.dates import current_date_in_india
from app.repositories.financial import FinancialRepository
from app.schemas.financial import (
    AccountRead, BalanceRead, ListFilters, OverviewRead, PlannedCashFlowRead,
    TransactionRead, UserRead,
)
from db import get_session

router = APIRouter(prefix="/users", tags=["Financial data"])


def repository(session: Annotated[AsyncSession, Depends(get_session)]):
    return FinancialRepository(session)


Repo = Annotated[FinancialRepository, Depends(repository)]


async def current_user(user_id: UUID, repo: Repo):
    user = await repo.user(user_id)
    if user is None:
        raise HTTPException(404, "User not found")
    return user


ScopedUser = Annotated[User, Depends(current_user)]
Filters = Annotated[ListFilters, Query()]


async def require_account(repo, user_id, account_id):
    if await repo.account(user_id, account_id) is None:
        raise HTTPException(404, "Account not found")


@router.get("", response_model=list[UserRead])
async def list_users(repo: Repo, limit: Annotated[int, Query(ge=1, le=1000)] = 100,
                     offset: Annotated[int, Query(ge=0)] = 0):
    return await repo.users(limit, offset)


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user: ScopedUser):
    return user


@router.get("/{user_id}/accounts", response_model=list[AccountRead])
async def list_accounts(user: ScopedUser, repo: Repo, as_of: date | None = None):
    return await repo.accounts(user.id, as_of)


@router.get("/{user_id}/accounts/{account_id}/balances", response_model=list[BalanceRead])
async def list_balances(account_id: UUID, user: ScopedUser, repo: Repo, filters: Filters):
    await require_account(repo, user.id, account_id)
    return await repo.balances(account_id, filters)


@router.get("/{user_id}/transactions", response_model=list[TransactionRead])
async def list_transactions(user: ScopedUser, repo: Repo, filters: Filters):
    if filters.account_id:
        await require_account(repo, user.id, filters.account_id)
    return await repo.transactions(user.id, filters)


@router.get("/{user_id}/planned-cash-flows", response_model=list[PlannedCashFlowRead])
async def list_planned(user: ScopedUser, repo: Repo, filters: Filters):
    if filters.account_id:
        await require_account(repo, user.id, filters.account_id)
    return await repo.planned_cash_flows(user.id, filters)


@router.get("/{user_id}/overview", response_model=OverviewRead)
async def get_overview(user: ScopedUser, repo: Repo, as_of: date | None = None):
    return await repo.overview(user.id, as_of or current_date_in_india())
