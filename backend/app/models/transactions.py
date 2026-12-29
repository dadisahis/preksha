from datetime import date, datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger, CheckConstraint, Date, DateTime, Float, ForeignKey, Index, LargeBinary,
    Integer, String, Text, UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, Entity


class Tag(Entity, Base):
    __tablename__ = "transaction_tags"
    __table_args__ = (UniqueConstraint("user_id", "normalized_name", name="uq_tag_user_name"),)

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(60))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    normalized_name: Mapped[str] = mapped_column(String(60))


class LedgerEntryTag(Entity, Base):
    __tablename__ = "ledger_entry_tags"
    __table_args__ = (
        UniqueConstraint("ledger_entry_id", "tag_id", name="uq_ledger_tag"),
        Index("ix_ledger_entry_tags_tag", "tag_id"),
    )

    ledger_entry_id: Mapped[UUID] = mapped_column(ForeignKey("ledger_entries.id", ondelete="CASCADE"))
    tag_id: Mapped[UUID] = mapped_column(ForeignKey("transaction_tags.id", ondelete="CASCADE"))


class StatementImport(Entity, Base):
    __tablename__ = "statement_imports"
    __table_args__ = (
        CheckConstraint("status IN ('submitting', 'processing', 'review', 'completed', 'failed')",
                        name="ck_statement_import_status"),
        Index("ix_statement_imports_user_created", "user_id", "created_at"),
        Index("ix_statement_imports_status", "status"),
    )

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="submitting")
    original_filename: Mapped[str] = mapped_column(String(255))
    file_sha256: Mapped[str] = mapped_column(String(64))
    upload_content: Mapped[bytes | None] = mapped_column(LargeBinary)
    language: Mapped[str] = mapped_column(String(12))
    sarvam_job_id: Mapped[str | None] = mapped_column(String(64), index=True)
    institution_name: Mapped[str | None] = mapped_column(String(160))
    account_suffix: Mapped[str | None] = mapped_column(String(4))
    account_id: Mapped[UUID | None] = mapped_column(ForeignKey("accounts.id"))
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class StatementImportRow(Entity, Base):
    __tablename__ = "statement_import_rows"
    __table_args__ = (
        UniqueConstraint("import_id", "row_index", name="uq_import_row_index"),
        UniqueConstraint("ledger_entry_id", name="uq_import_row_ledger_entry"),
        CheckConstraint("status IN ('review', 'ready', 'added', 'duplicate', 'invalid')",
                        name="ck_statement_import_row_status"),
        Index("ix_statement_import_rows_import", "import_id", "row_index"),
    )

    import_id: Mapped[UUID] = mapped_column(ForeignKey("statement_imports.id", ondelete="CASCADE"))
    row_index: Mapped[int] = mapped_column(Integer)
    occurred_on: Mapped[date | None] = mapped_column(Date)
    amount_paise: Mapped[int | None] = mapped_column(BigInteger)
    kind: Mapped[str | None] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(Text)
    counterparty_name: Mapped[str | None] = mapped_column(String(240))
    payment_channel: Mapped[str | None] = mapped_column(String(24))
    transaction_reference: Mapped[str | None] = mapped_column(String(128))
    category: Mapped[str | None] = mapped_column(String(64))
    confidence: Mapped[float | None] = mapped_column(Float)
    source_page: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(16), default="review")
    ledger_entry_id: Mapped[UUID | None] = mapped_column(ForeignKey("ledger_entries.id"))


class StatementImportRowTag(Entity, Base):
    __tablename__ = "statement_import_row_tags"
    __table_args__ = (UniqueConstraint("row_id", "tag_id", name="uq_import_row_tag"),)

    row_id: Mapped[UUID] = mapped_column(ForeignKey("statement_import_rows.id", ondelete="CASCADE"))
    tag_id: Mapped[UUID] = mapped_column(ForeignKey("transaction_tags.id", ondelete="CASCADE"))
