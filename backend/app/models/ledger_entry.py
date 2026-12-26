from datetime import date
from uuid import UUID
from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, ForeignKeyConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, Entity


class LedgerEntry(Entity, Base):
    """Signed change to the account's net value. Transfers are excluded from spending."""

    __tablename__ = "ledger_entries"
    __table_args__ = (
        Index("ix_entries_account_date", "account_id", "occurred_on"),
        Index("ix_entries_planned_cash_flow", "planned_cash_flow_id"),
        ForeignKeyConstraint(
            ["planned_cash_flow_id", "account_id"],
            ["planned_cash_flows.id", "planned_cash_flows.account_id"],
            name="fk_entries_plan_account",
        ),
        CheckConstraint(
            "payment_channel IN ('upi', 'card', 'neft', 'imps', 'rtgs', "
            "'cash', 'atm', 'auto_debit', 'internal_transfer', 'other')",
            name="ck_entries_channel",
        ),
        CheckConstraint("amount_paise <> 0", name="ck_entries_nonzero"),
        CheckConstraint(
            "kind IN ('income', 'expense', 'transfer', 'adjustment')", name="ck_entries_kind"
        ),
    )

    account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    occurred_on: Mapped[date]
    amount_paise: Mapped[int] = mapped_column(BigInteger)
    kind: Mapped[str]
    category: Mapped[str | None]


    description: Mapped[str | None]
    counterparty_name: Mapped[str | None]
    payment_channel: Mapped[str | None]
    transaction_reference: Mapped[str | None]
    movement_group_id: Mapped[UUID | None]
    planned_cash_flow_id: Mapped[UUID | None]
