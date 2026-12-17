"""Stock instrument metadata ORM model."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.alert import PriceAlert
    from app.models.backtest import BacktestRun
    from app.models.portfolio import PortfolioHolding
    from app.models.price_history import PriceHistory
    from app.models.transaction import Transaction
    from app.models.watchlist import WatchlistStock


class Stock(Base, TimestampMixin):
    """Tracked equity/stock instrument."""

    __tablename__ = "stocks"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    symbol: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        index=True,
        nullable=False,
    )
    company_name: Mapped[str] = mapped_column(
        String(255),
        index=True,
        nullable=False,
    )
    exchange: Mapped[str | None] = mapped_column(String(64), nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    sector: Mapped[str | None] = mapped_column(String(120), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    price_history: Mapped[list[PriceHistory]] = relationship(
        back_populates="stock",
        cascade="all, delete-orphan",
    )
    transactions: Mapped[list[Transaction]] = relationship(
        back_populates="stock",
    )
    holdings: Mapped[list[PortfolioHolding]] = relationship(
        back_populates="stock",
    )
    watchlist_items: Mapped[list[WatchlistStock]] = relationship(
        back_populates="stock",
        cascade="all, delete-orphan",
    )
    price_alerts: Mapped[list[PriceAlert]] = relationship(
        back_populates="stock",
        cascade="all, delete-orphan",
    )
    backtest_runs: Mapped[list[BacktestRun]] = relationship(
        back_populates="stock",
        cascade="all, delete-orphan",
    )
