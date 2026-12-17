# StockPulse – Stock Market Intelligence & Portfolio Analytics Platform

StockPulse is a production-style Python backend application built with FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, Redis, Celery, Pandas, and NumPy. It provides virtual portfolio management, market data caching, watchlists, automated price alerts, technical indicators, portfolio analytics, and historical strategy backtesting.

> **Current Implementation Status:** Phase 1 (Core infrastructure, configuration, FastAPI setup, SQLAlchemy 2.0 models, Alembic migrations, Celery skeleton, and Docker Compose).

---

## Tech Stack

- **API Framework:** FastAPI + Uvicorn + Pydantic v2
- **Database & Migrations:** PostgreSQL 16 + SQLAlchemy 2.0 + Alembic
- **Caching & Task Queue:** Redis 7 + Celery + Celery Beat
- **Auth & Security:** PyJWT + bcrypt
- **Analytics & Market Data:** Pandas, NumPy, yfinance (modular provider)
- **Testing & Deployment:** Pytest, Docker, Docker Compose

---

## Folder Structure

```text
stockPulse/
├── app/
│   ├── main.py
│   ├── core/          # Config, DB engine, Redis client, security, exceptions
│   ├── models/        # SQLAlchemy 2.0 ORM models
│   ├── api/v1/        # Versioned REST API routers
│   └── workers/       # Celery app configuration
├── alembic/           # Database migrations
├── scripts/           # Startup & service readiness scripts
├── tests/             # Pytest test suite
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── PROJECT_BRIEF.md
```

---

## Database Schema (Phase 1)

All monetary and quantity fields use `NUMERIC(18, 4)` / `NUMERIC(18, 6)` to avoid floating-point rounding errors:

- `users`: Registered user accounts and bcrypt password hashes
- `stocks`: Equity instrument metadata (`symbol`, `company_name`, `exchange`, `currency`)
- `portfolios`: User-owned virtual portfolios
- `portfolio_holdings`: Derived per-stock open position (`quantity`, `average_buy_price`, `total_invested`, `realized_pnl`), maintained atomically on every transaction
- `transactions`: Immutable ledger of simulated `BUY` and `SELL` orders
- `watchlists` & `watchlist_stocks`: User watchlists with DB-level unique `(watchlist_id, stock_id)` enforcement
- `price_history`: Cached historical OHLCV bars (`1d`, `1wk`, `1mo`)
- `price_alerts` & `alert_logs`: Threshold alerts (`ABOVE`/`BELOW`), duplicate-trigger state tracking, and delivery audit logs
- `portfolio_snapshots`: Historical daily portfolio valuations and return percentages
- `backtest_runs`: Persisted strategy backtest results

---

## Local Setup (Windows PowerShell)

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   ```powershell
   Copy-Item .env.example .env
   ```

3. **Run database migrations (requires PostgreSQL running):**
   ```powershell
   alembic upgrade head
   ```

4. **Start FastAPI locally:**
   ```powershell
   uvicorn app.main:app --reload
   ```
   Swagger documentation is available at `http://127.0.0.1:8000/docs`.

5. **Run tests:**
   ```powershell
   pytest -v
   ```

---

## Docker Setup

Run the full stack (PostgreSQL, Redis, FastAPI, Celery Worker, Celery Beat):

```powershell
docker-compose up --build
```
