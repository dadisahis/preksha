from datetime import datetime
from uuid import UUID
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base, Entity


class Chat(Entity, Base):
    __tablename__ = "chats"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())



class Message(Entity, Base):
    __tablename__ = "messages"
    __table_args__ = (
        UniqueConstraint("chat_id", "position", name="uq_message_chat_position"),
        CheckConstraint("position >= 1", name="ck_message_position"),
        CheckConstraint("role IN ('user', 'assistant')", name="ck_message_role"),
    )

    chat_id: Mapped[UUID] = mapped_column(ForeignKey("chats.id"))
    position: Mapped[int]
    role: Mapped[str]
    content: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

