"""Historical OHLCV price record ORM model."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Date,
    ForeignKey,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.stock import Stock


class PriceHistory(Base, TimestampMixin):
    """Stored historical OHLCV bar for a stock and interval."""

    __tablename__ = "price_history"
    __table_args__ = (
        UniqueConstraint(
            "stock_id",
            "interval",
            "price_date",
            name="uq_price_history_stock_interval_date",
        ),
        Index(
            "ix_price_history_stock_interval_date",
            "stock_id",
            "interval",
            "price_date",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    stock_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("stocks.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    interval: Mapped[str] = mapped_column(String(10), default="1d", nullable=False)
    price_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    open_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    high_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    low_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    close_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    adjusted_close: Mapped[Decimal | None] = mapped_column(Numeric(18, 4), nullable=True)
    volume: Mapped[int | None] = mapped_column(BigInteger, nullable=True)

    stock: Mapped[Stock] = relationship(back_populates="price_history")
