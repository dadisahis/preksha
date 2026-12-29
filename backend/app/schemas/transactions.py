from datetime import date, datetime
from uuid import UUID

from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.categories import TRANSACTION_CATEGORIES


class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value or value.startswith("#"):
            raise ValueError("Enter a tag name without the # prefix")
        return value

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None


class TagRead(BaseModel):
    id: UUID
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class TransactionManagedRead(BaseModel):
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
    tags: list[TagRead]


class TransactionPage(BaseModel):
    items: list[TransactionManagedRead]
    total: int
    income_count: int
    expense_count: int
    transfer_count: int


class TransactionUpdate(BaseModel):
    category: str | None = None
    tag_ids: list[UUID] = Field(default_factory=list, max_length=30)

    @field_validator("category")
    @classmethod
    def canonical_category(cls, value: str | None) -> str | None:
        if value is not None and value not in TRANSACTION_CATEGORIES:
            raise ValueError("Choose a supported transaction category")
        return value


class ImportRowRead(BaseModel):
    id: UUID
    row_index: int
    occurred_on: date | None
    amount_paise: int | None
    kind: str | None
    description: str
    counterparty_name: str | None
    payment_channel: str | None
    transaction_reference: str | None
    category: str | None
    confidence: float | None
    source_page: int | None
    status: str
    duplicate: bool = False
    tags: list[TagRead]


class StatementImportRead(BaseModel):
    id: UUID
    status: str
    original_filename: str
    language: str
    institution_name: str | None
    account_suffix: str | None
    account_id: UUID | None
    error_message: str | None
    created_at: datetime
    rows: list[ImportRowRead]


class ImportRowUpdate(BaseModel):
    occurred_on: date | None = None
    amount_paise: int | None = Field(default=None, ne=0)
    kind: Literal["income", "expense", "transfer", "adjustment"] | None = None
    description: str | None = Field(default=None, min_length=1, max_length=1000)
    category: str | None = None
    tag_ids: list[UUID] = Field(default_factory=list, max_length=30)
    reviewed: bool = True

    @field_validator("category")
    @classmethod
    def canonical_category(cls, value: str | None) -> str | None:
        if value is not None and value not in TRANSACTION_CATEGORIES:
            raise ValueError("Choose a supported transaction category")
        return value


class ApproveImport(BaseModel):
    account_id: UUID
    row_ids: list[UUID] = Field(min_length=1, max_length=1000)

