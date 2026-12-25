"""Expand user identity and localization preferences."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY

revision = "593ec3eb4c8d"
down_revision = "a2b743583fa6"
branch_labels = None
depends_on = None


def upgrade():
    # Required identity fields need real values when upgrading populated installations.
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM users")):
        raise RuntimeError("Populate user identity fields through a staged migration before upgrading existing users.")
    op.alter_column("users", "display_name", type_=sa.String(200))
    op.add_column("users", sa.Column("email", sa.String(254), nullable=False))
    op.add_column("users", sa.Column("phone_number", sa.String(16), nullable=True))
    op.add_column("users", sa.Column("country_code", sa.String(2), nullable=False))
    op.add_column("users", sa.Column("preferred_languages", ARRAY(sa.String(35)), nullable=False))
    for name in ("created_at", "updated_at"):
        op.add_column("users", sa.Column(name, sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.drop_column("users", "preferred_language")
    op.create_unique_constraint("uq_users_email", "users", ["email"])
    op.create_unique_constraint("uq_users_phone", "users", ["phone_number"])
    checks = {
        "ck_users_name": "length(trim(display_name)) > 0",
        "ck_users_email": "email = lower(trim(email)) AND email LIKE '%_@_%._%'",
        "ck_users_country": "country_code ~ '^[A-Z]{2}$'",
        "ck_users_phone": "phone_number ~ '^[+][1-9][0-9]{1,14}$'",
        "ck_users_languages": "cardinality(preferred_languages) > 0 AND array_ndims(preferred_languages) = 1 AND array_position(preferred_languages, NULL) IS NULL AND NOT ('' = ANY(preferred_languages))",
    }
    for name, expression in checks.items():
        op.create_check_constraint(name, "users", expression)


def downgrade():
    op.add_column("users", sa.Column("preferred_language", sa.String(), nullable=True))
    op.execute("UPDATE users SET preferred_language = preferred_languages[1]")
    for name in ("name", "email", "country", "phone", "languages"):
        op.drop_constraint("ck_users_" + name, "users", type_="check")
    op.drop_constraint("uq_users_email", "users", type_="unique")
    op.drop_constraint("uq_users_phone", "users", type_="unique")
    for name in ("updated_at", "created_at", "preferred_languages", "country_code", "phone_number", "email"):
        op.drop_column("users", name)
    op.alter_column("users", "display_name", type_=sa.String())
