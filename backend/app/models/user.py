from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, Entity


class User(Entity, Base):
    __tablename__ = "users"


    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        UniqueConstraint("phone_number", name="uq_users_phone"),
        CheckConstraint("length(trim(display_name)) > 0", name="ck_users_name"),
        CheckConstraint(
            "email = lower(trim(email)) AND email LIKE '%_@_%._%'", name="ck_users_email"
        ),
        CheckConstraint("country_code ~ '^[A-Z]{2}$'", name="ck_users_country"),
        CheckConstraint("phone_number ~ '^[+][1-9][0-9]{1,14}$'", name="ck_users_phone"),
        CheckConstraint(
            "cardinality(preferred_languages) > 0 "
            "AND array_ndims(preferred_languages) = 1 "
            "AND array_position(preferred_languages, NULL) IS NULL "
            "AND NOT ('' = ANY(preferred_languages))",
            name="ck_users_languages",
        ),
    )

    display_name: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(254))
    phone_number: Mapped[str | None] = mapped_column(String(16))
    country_code: Mapped[str] = mapped_column(String(2))
    # Ordered language tags. First is the default locale. Assign a new list on edits.
    preferred_languages: Mapped[list[str]] = mapped_column(ARRAY(String(35)))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

