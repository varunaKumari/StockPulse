"""PriceAlert and AlertLog ORM models."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.stock import Stock
    from app.models.user import User


class AlertCondition(str, enum.Enum):
    """Supported threshold comparison operators for price alerts."""

    ABOVE = "ABOVE"
    BELOW = "BELOW"


class PriceAlert(Base, TimestampMixin):
    """Automated price threshold alert configured by a user."""

    __tablename__ = "price_alerts"
    __table_args__ = (
        CheckConstraint("target_price > 0", name="ck_price_alert_target_positive"),
        CheckConstraint("cooldown_minutes >= 0", name="ck_price_alert_cooldown_non_negative"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    stock_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("stocks.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    condition: Mapped[AlertCondition] = mapped_column(
        Enum(AlertCondition, native_enum=False, length=10),
        nullable=False,
    )
    target_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        index=True,
        nullable=False,
    )
    was_condition_met: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    cooldown_minutes: Mapped[int] = mapped_column(
        Integer,
        default=60,
        nullable=False,
    )
    last_triggered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_triggered_price: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 4),
        nullable=True,
    )

    user: Mapped[User] = relationship(back_populates="price_alerts")
    stock: Mapped[Stock] = relationship(back_populates="price_alerts")
    logs: Mapped[list[AlertLog]] = relationship(
        back_populates="alert",
        cascade="all, delete-orphan",
    )


class AlertLog(Base, TimestampMixin):
    """Execution audit record when a price alert triggers."""

    __tablename__ = "alert_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    alert_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("price_alerts.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    triggered_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    message: Mapped[str] = mapped_column(String(500), nullable=False)
    notification_status: Mapped[str] = mapped_column(
        String(32),
        default="PENDING",
        nullable=False,
    )
    notification_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    triggered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
        nullable=False,
    )

    alert: Mapped[PriceAlert] = relationship(back_populates="logs")
