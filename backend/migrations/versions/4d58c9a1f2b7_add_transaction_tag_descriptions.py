"""Add optional descriptions to transaction tags."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "4d58c9a1f2b7"
down_revision: Union[str, Sequence[str], None] = "c7a4b2e90d11"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("transaction_tags", sa.Column("description", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("transaction_tags", "description")
