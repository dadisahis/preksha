"""Add transaction tags and queued statement import drafts."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c7a4b2e90d11"
down_revision: Union[str, Sequence[str], None] = "21f03c4e7b0b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("accounts", sa.Column("account_suffix", sa.String(length=4), nullable=True))
    op.create_table(
        "transaction_tags",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=60), nullable=False),
        sa.Column("normalized_name", sa.String(length=60), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "normalized_name", name="uq_tag_user_name"),
    )
    op.create_index("ix_transaction_tags_user_id", "transaction_tags", ["user_id"])
    op.create_table(
        "ledger_entry_tags",
        sa.Column("ledger_entry_id", sa.Uuid(), nullable=False),
        sa.Column("tag_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["ledger_entry_id"], ["ledger_entries.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tag_id"], ["transaction_tags.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ledger_entry_id", "tag_id", name="uq_ledger_tag"),
    )
    op.create_index("ix_ledger_entry_tags_tag", "ledger_entry_tags", ["tag_id"])
    op.create_table(
        "statement_imports",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("file_sha256", sa.String(length=64), nullable=False),
        sa.Column("upload_content", sa.LargeBinary(), nullable=True),
        sa.Column("language", sa.String(length=12), nullable=False),
        sa.Column("sarvam_job_id", sa.String(length=64), nullable=True),
        sa.Column("institution_name", sa.String(length=160), nullable=True),
        sa.Column("account_suffix", sa.String(length=4), nullable=True),
        sa.Column("account_id", sa.Uuid(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("status IN ('submitting', 'processing', 'review', 'completed', 'failed')",
                           name="ck_statement_import_status"),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_statement_imports_user_id", "statement_imports", ["user_id"])
    op.create_index("ix_statement_imports_user_created", "statement_imports", ["user_id", "created_at"])
    op.create_index("ix_statement_imports_status", "statement_imports", ["status"])
    op.create_index("ix_statement_imports_sarvam_job_id", "statement_imports", ["sarvam_job_id"])
    op.create_table(
        "statement_import_rows",
        sa.Column("import_id", sa.Uuid(), nullable=False),
        sa.Column("row_index", sa.Integer(), nullable=False),
        sa.Column("occurred_on", sa.Date(), nullable=True),
        sa.Column("amount_paise", sa.BigInteger(), nullable=True),
        sa.Column("kind", sa.String(length=16), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("counterparty_name", sa.String(length=240), nullable=True),
        sa.Column("payment_channel", sa.String(length=24), nullable=True),
        sa.Column("transaction_reference", sa.String(length=128), nullable=True),
        sa.Column("category", sa.String(length=64), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("source_page", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("ledger_entry_id", sa.Uuid(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("status IN ('review', 'ready', 'added', 'duplicate', 'invalid')",
                           name="ck_statement_import_row_status"),
        sa.ForeignKeyConstraint(["import_id"], ["statement_imports.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["ledger_entry_id"], ["ledger_entries.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("import_id", "row_index", name="uq_import_row_index"),
        sa.UniqueConstraint("ledger_entry_id", name="uq_import_row_ledger_entry"),
    )
    op.create_index("ix_statement_import_rows_import", "statement_import_rows", ["import_id", "row_index"])
    op.create_table(
        "statement_import_row_tags",
        sa.Column("row_id", sa.Uuid(), nullable=False),
        sa.Column("tag_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["row_id"], ["statement_import_rows.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tag_id"], ["transaction_tags.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("row_id", "tag_id", name="uq_import_row_tag"),
    )


def downgrade() -> None:
    op.drop_table("statement_import_row_tags")
    op.drop_index("ix_statement_import_rows_import", table_name="statement_import_rows")
    op.drop_table("statement_import_rows")
    op.drop_index("ix_statement_imports_sarvam_job_id", table_name="statement_imports")
    op.drop_index("ix_statement_imports_status", table_name="statement_imports")
    op.drop_index("ix_statement_imports_user_created", table_name="statement_imports")
    op.drop_index("ix_statement_imports_user_id", table_name="statement_imports")
    op.drop_table("statement_imports")
    op.drop_index("ix_ledger_entry_tags_tag", table_name="ledger_entry_tags")
    op.drop_table("ledger_entry_tags")
    op.drop_index("ix_transaction_tags_user_id", table_name="transaction_tags")
    op.drop_table("transaction_tags")
    op.drop_column("accounts", "account_suffix")
