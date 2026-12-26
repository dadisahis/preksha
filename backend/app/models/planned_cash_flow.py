from datetime import date
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, Entity


class PlannedCashFlow(Entity, Base):
    """A dated expectation or commitment, retained after settlement."""
    __tablename__ = "planned_cash_flows"
    __table_args__ = (
        UniqueConstraint("id", "account_id", name="uq_planned_id_account"),
        Index("ix_planned_account_date", "account_id", "scheduled_date"),
        CheckConstraint("direction IN ('inflow', 'outflow')", name="ck_planned_direction"),
        CheckConstraint("amount_paise > 0", name="ck_planned_positive"),
        CheckConstraint("length(trim(description)) > 0", name="ck_planned_description"),
    )

    account_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    direction: Mapped[str]
    amount_paise: Mapped[int] = mapped_column(BigInteger)
    scheduled_date: Mapped[date]
    description: Mapped[str]
    category: Mapped[str | None]
    is_essential: Mapped[bool] = mapped_column(server_default="true")
    allows_reduction: Mapped[bool] = mapped_column(server_default="false")
    allows_postponement: Mapped[bool] = mapped_column(server_default="false")
