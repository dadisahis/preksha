"""Language-independent spending-summary input and evidence contracts."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.categories import SpendingCategory, SpendingGroup


class SpendingSummaryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    category: SpendingCategory | SpendingGroup | None
    start_date: date
    end_date: date
    account_ids: tuple[UUID, ...] | None = Field(default=None, min_length=1)
    currency_code: Literal["INR"] = "INR"

    @model_validator(mode="after")
    def validate_scope(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        if self.account_ids and len(set(self.account_ids)) != len(self.account_ids):
            raise ValueError("account_ids must be unique")
        return self


class SpendingEvidence(BaseModel):
    id: UUID
    account_id: UUID
    occurred_on: date
    category: str | None
    amount_paise: int


class SpendingSummary(BaseModel):
    user_id: UUID
    category: SpendingCategory | SpendingGroup | None
    resolved_categories: tuple[SpendingCategory, ...] | None
    account_ids: tuple[UUID, ...]
    start_date: date
    end_date: date
    currency_code: Literal["INR"]
    gross_spent_paise: int
    refunds_paise: int
    net_spent_paise: int
    transaction_count: int
    evidence: tuple[SpendingEvidence, ...]
    evidence_truncated: bool
