from datetime import date
from uuid import UUID
from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, Entity


class Account(Entity, Base):
    __tablename__ = "accounts"
    __table_args__ = (
        CheckConstraint(
            "kind IN ('cash', 'bank', 'demat', 'provident_fund', 'fixed_deposit', 'credit_card', 'loan')",
            name="ck_accounts_kind",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str]
    kind: Mapped[str]
    institution_name: Mapped[str | None]
    currency_code: Mapped[str] = mapped_column(String(3), server_default="INR")
    account_suffix: Mapped[str | None] = mapped_column(String(4))



class AccountBalance(Entity, Base):
    """End-of-day net value in INR paise. Amounts owed are negative."""

    __tablename__ = "account_balances"
    __table_args__ = (UniqueConstraint("account_id", "as_of", name="uq_balance_account_date"),)

    account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    as_of: Mapped[date]
    balance_paise: Mapped[int] = mapped_column(BigInteger)

