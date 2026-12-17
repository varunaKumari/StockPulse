"""Initial database schema migration.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-17 15:56:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "stocks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("company_name", sa.String(length=255), nullable=False),
        sa.Column("exchange", sa.String(length=64), nullable=True),
        sa.Column("currency", sa.String(length=10), nullable=False),
        sa.Column("sector", sa.String(length=120), nullable=True),
        sa.Column("industry", sa.String(length=120), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_stocks"),
    )
    op.create_index("ix_stocks_symbol", "stocks", ["symbol"], unique=True)
    op.create_index("ix_stocks_company_name", "stocks", ["company_name"], unique=False)

    op.create_table(
        "portfolios",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("base_currency", sa.String(length=10), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_portfolios_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_portfolios"),
        sa.UniqueConstraint("user_id", "name", name="uq_portfolios_user_id_name"),
    )
    op.create_index("ix_portfolios_user_id", "portfolios", ["user_id"], unique=False)

    op.create_table(
        "watchlists",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_watchlists_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_watchlists"),
        sa.UniqueConstraint("user_id", "name", name="uq_watchlists_user_id_name"),
    )
    op.create_index("ix_watchlists_user_id", "watchlists", ["user_id"], unique=False)

    op.create_table(
        "portfolio_holdings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("portfolio_id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=18, scale=6), nullable=False),
        sa.Column("average_buy_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("total_invested", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("realized_pnl", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("quantity >= 0", name="ck_portfolio_holdings_ck_holding_quantity_non_negative"),
        sa.CheckConstraint("average_buy_price >= 0", name="ck_portfolio_holdings_ck_holding_avg_price_non_negative"),
        sa.CheckConstraint("total_invested >= 0", name="ck_portfolio_holdings_ck_holding_total_invested_non_negative"),
        sa.ForeignKeyConstraint(["portfolio_id"], ["portfolios.id"], name="fk_portfolio_holdings_portfolio_id_portfolios", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_portfolio_holdings_stock_id_stocks", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_portfolio_holdings"),
        sa.UniqueConstraint("portfolio_id", "stock_id", name="uq_portfolio_holdings_portfolio_stock"),
    )
    op.create_index("ix_portfolio_holdings_portfolio_id", "portfolio_holdings", ["portfolio_id"], unique=False)
    op.create_index("ix_portfolio_holdings_stock_id", "portfolio_holdings", ["stock_id"], unique=False)

    op.create_table(
        "transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("portfolio_id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("transaction_type", sa.Enum("BUY", "SELL", name="transactiontype", native_enum=False, length=10), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=18, scale=6), nullable=False),
        sa.Column("price_per_share", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("fees", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("total_amount", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("realized_pnl", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("executed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("notes", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_transactions_ck_transaction_quantity_positive"),
        sa.CheckConstraint("price_per_share > 0", name="ck_transactions_ck_transaction_price_positive"),
        sa.CheckConstraint("fees >= 0", name="ck_transactions_ck_transaction_fees_non_negative"),
        sa.ForeignKeyConstraint(["portfolio_id"], ["portfolios.id"], name="fk_transactions_portfolio_id_portfolios", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_transactions_stock_id_stocks", ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name="pk_transactions"),
    )
    op.create_index("ix_transactions_portfolio_id", "transactions", ["portfolio_id"], unique=False)
    op.create_index("ix_transactions_stock_id", "transactions", ["stock_id"], unique=False)
    op.create_index("ix_transactions_portfolio_executed_at", "transactions", ["portfolio_id", "executed_at"], unique=False)
    op.create_index("ix_transactions_portfolio_stock", "transactions", ["portfolio_id", "stock_id"], unique=False)

    op.create_table(
        "watchlist_stocks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("watchlist_id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_watchlist_stocks_stock_id_stocks", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["watchlist_id"], ["watchlists.id"], name="fk_watchlist_stocks_watchlist_id_watchlists", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_watchlist_stocks"),
        sa.UniqueConstraint("watchlist_id", "stock_id", name="uq_watchlist_stocks_watchlist_stock"),
    )
    op.create_index("ix_watchlist_stocks_watchlist_id", "watchlist_stocks", ["watchlist_id"], unique=False)
    op.create_index("ix_watchlist_stocks_stock_id", "watchlist_stocks", ["stock_id"], unique=False)

    op.create_table(
        "price_history",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("interval", sa.String(length=10), nullable=False),
        sa.Column("price_date", sa.Date(), nullable=False),
        sa.Column("open_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("high_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("low_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("close_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("adjusted_close", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("volume", sa.BigInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_price_history_stock_id_stocks", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_price_history"),
        sa.UniqueConstraint("stock_id", "interval", "price_date", name="uq_price_history_stock_interval_date"),
    )
    op.create_index("ix_price_history_stock_id", "price_history", ["stock_id"], unique=False)
    op.create_index("ix_price_history_price_date", "price_history", ["price_date"], unique=False)
    op.create_index("ix_price_history_stock_interval_date", "price_history", ["stock_id", "interval", "price_date"], unique=False)

    op.create_table(
        "price_alerts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("condition", sa.Enum("ABOVE", "BELOW", name="alertcondition", native_enum=False, length=10), nullable=False),
        sa.Column("target_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("was_condition_met", sa.Boolean(), nullable=False),
        sa.Column("cooldown_minutes", sa.Integer(), nullable=False),
        sa.Column("last_triggered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_triggered_price", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("target_price > 0", name="ck_price_alerts_ck_price_alert_target_positive"),
        sa.CheckConstraint("cooldown_minutes >= 0", name="ck_price_alerts_ck_price_alert_cooldown_non_negative"),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_price_alerts_stock_id_stocks", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_price_alerts_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_price_alerts"),
    )
    op.create_index("ix_price_alerts_user_id", "price_alerts", ["user_id"], unique=False)
    op.create_index("ix_price_alerts_stock_id", "price_alerts", ["stock_id"], unique=False)
    op.create_index("ix_price_alerts_is_active", "price_alerts", ["is_active"], unique=False)

    op.create_table(
        "alert_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("alert_id", sa.Uuid(), nullable=False),
        sa.Column("triggered_price", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("message", sa.String(length=500), nullable=False),
        sa.Column("notification_status", sa.String(length=32), nullable=False),
        sa.Column("notification_error", sa.Text(), nullable=True),
        sa.Column("triggered_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["alert_id"], ["price_alerts.id"], name="fk_alert_logs_alert_id_price_alerts", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_alert_logs"),
    )
    op.create_index("ix_alert_logs_alert_id", "alert_logs", ["alert_id"], unique=False)
    op.create_index("ix_alert_logs_triggered_at", "alert_logs", ["triggered_at"], unique=False)

    op.create_table(
        "portfolio_snapshots",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("portfolio_id", sa.Uuid(), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("total_invested", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("market_value", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("realized_pnl", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("unrealized_pnl", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("total_return_pct", sa.Numeric(precision=10, scale=4), nullable=False),
        sa.Column("daily_return_pct", sa.Numeric(precision=10, scale=4), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["portfolio_id"], ["portfolios.id"], name="fk_portfolio_snapshots_portfolio_id_portfolios", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_portfolio_snapshots"),
        sa.UniqueConstraint("portfolio_id", "snapshot_date", name="uq_portfolio_snapshots_portfolio_date"),
    )
    op.create_index("ix_portfolio_snapshots_portfolio_id", "portfolio_snapshots", ["portfolio_id"], unique=False)
    op.create_index("ix_portfolio_snapshots_snapshot_date", "portfolio_snapshots", ["snapshot_date"], unique=False)

    op.create_table(
        "backtest_runs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("stock_id", sa.Uuid(), nullable=False),
        sa.Column("strategy_name", sa.String(length=64), nullable=False),
        sa.Column("parameters", sa.JSON(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("initial_capital", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("final_capital", sa.Numeric(precision=18, scale=4), nullable=False),
        sa.Column("total_return_pct", sa.Numeric(precision=10, scale=4), nullable=False),
        sa.Column("number_of_trades", sa.Integer(), nullable=False),
        sa.Column("winning_trades", sa.Integer(), nullable=False),
        sa.Column("losing_trades", sa.Integer(), nullable=False),
        sa.Column("max_drawdown_pct", sa.Numeric(precision=10, scale=4), nullable=False),
        sa.Column("trades_detail", sa.JSON(), nullable=False),
        sa.Column("disclaimer", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["stock_id"], ["stocks.id"], name="fk_backtest_runs_stock_id_stocks", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_backtest_runs_user_id_users", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_backtest_runs"),
    )
    op.create_index("ix_backtest_runs_user_id", "backtest_runs", ["user_id"], unique=False)
    op.create_index("ix_backtest_runs_stock_id", "backtest_runs", ["stock_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_backtest_runs_stock_id", table_name="backtest_runs")
    op.drop_index("ix_backtest_runs_user_id", table_name="backtest_runs")
    op.drop_table("backtest_runs")

    op.drop_index("ix_portfolio_snapshots_snapshot_date", table_name="portfolio_snapshots")
    op.drop_index("ix_portfolio_snapshots_portfolio_id", table_name="portfolio_snapshots")
    op.drop_table("portfolio_snapshots")

    op.drop_index("ix_alert_logs_triggered_at", table_name="alert_logs")
    op.drop_index("ix_alert_logs_alert_id", table_name="alert_logs")
    op.drop_table("alert_logs")

    op.drop_index("ix_price_alerts_is_active", table_name="price_alerts")
    op.drop_index("ix_price_alerts_stock_id", table_name="price_alerts")
    op.drop_index("ix_price_alerts_user_id", table_name="price_alerts")
    op.drop_table("price_alerts")

    op.drop_index("ix_price_history_stock_interval_date", table_name="price_history")
    op.drop_index("ix_price_history_price_date", table_name="price_history")
    op.drop_index("ix_price_history_stock_id", table_name="price_history")
    op.drop_table("price_history")

    op.drop_index("ix_watchlist_stocks_stock_id", table_name="watchlist_stocks")
    op.drop_index("ix_watchlist_stocks_watchlist_id", table_name="watchlist_stocks")
    op.drop_table("watchlist_stocks")

    op.drop_index("ix_transactions_portfolio_stock", table_name="transactions")
    op.drop_index("ix_transactions_portfolio_executed_at", table_name="transactions")
    op.drop_index("ix_transactions_stock_id", table_name="transactions")
    op.drop_index("ix_transactions_portfolio_id", table_name="transactions")
    op.drop_table("transactions")

    op.drop_index("ix_portfolio_holdings_stock_id", table_name="portfolio_holdings")
    op.drop_index("ix_portfolio_holdings_portfolio_id", table_name="portfolio_holdings")
    op.drop_table("portfolio_holdings")

    op.drop_index("ix_watchlists_user_id", table_name="watchlists")
    op.drop_table("watchlists")

    op.drop_index("ix_portfolios_user_id", table_name="portfolios")
    op.drop_table("portfolios")

    op.drop_index("ix_stocks_company_name", table_name="stocks")
    op.drop_index("ix_stocks_symbol", table_name="stocks")
    op.drop_table("stocks")

    op.drop_index("ix_users_username", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
