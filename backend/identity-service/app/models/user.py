import uuid

from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Boolean,
    DateTime
)

from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.postgresql import UUID

from app.db.database import Base


class User(Base):

    __tablename__ = "users"

    __table_args__ = {
        "schema": "identity"
    }

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
