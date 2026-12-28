"""Read-only HTTP response contracts. Monetary values are integer paise."""
from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ReadModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserRead(ReadModel):
    id: UUID
    display_name: str
    email: str
    phone_number: str | None
    country_code: str
    preferred_languages: list[str]
    created_at: datetime
    updated_at: datetime


class BalanceRead(ReadModel):
    id: UUID
    account_id: UUID
    as_of: date
    balance_paise: int


class AccountRead(ReadModel):
    id: UUID
    user_id: UUID
    name: str
    kind: str
    institution_name: str | None
    currency_code: str
    account_suffix: str | None = None
    latest_balance: BalanceRead | None = None


class TransactionRead(ReadModel):
    id: UUID
    account_id: UUID
    occurred_on: date
    amount_paise: int
    kind: str
    category: str | None
    description: str | None
    counterparty_name: str | None
    payment_channel: str | None
    transaction_reference: str | None
    movement_group_id: UUID | None
    planned_cash_flow_id: UUID | None


class PlannedCashFlowRead(ReadModel):
    id: UUID
    account_id: UUID
    direction: str
    amount_paise: int
    scheduled_date: date
    description: str
    category: str | None
    is_essential: bool
    allows_reduction: bool
    allows_postponement: bool
    settled_amount_paise: int
    remaining_amount_paise: int


class ListFilters(BaseModel):
    account_id: UUID | None = None
    start_date: date | None = None
    end_date: date | None = None
    as_of: date | None = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def ordered_dates(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be on or before end_date")
        return self


class OverviewRead(ReadModel):
    as_of: date
    currency_code: str
    available_balance_paise: int | None
    balance_data_complete: bool
    period_start: date
    period_end: date
    income_paise: int
    spending_paise: int
    cash_inflow_paise: int
    cash_outflow_paise: int
    net_cash_flow_paise: int
    upcoming_outflow_paise: int
    upcoming: list[PlannedCashFlowRead]
