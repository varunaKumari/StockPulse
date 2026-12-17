# PROJECT: StockPulse – Stock Market Intelligence & Portfolio Analytics Platform

## Overview

Build a complete, production-style Python backend application named **StockPulse**.

The application is an advanced stock market intelligence and virtual portfolio management platform demonstrating strong backend engineering skills with real business logic, database relationships, background processing, caching, authentication, testing, and deployment support.

---

# 1. TECHNOLOGY STACK

- Python 3.12+
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic
- Pydantic v2
- JWT authentication
- bcrypt password hashing
- Redis
- Celery
- Celery Beat
- Pandas
- NumPy
- yfinance (initial modular stock market data provider)
- Pytest
- Docker
- Docker Compose
- Uvicorn

Use environment variables for all secrets and configurations. Do not introduce unnecessary technologies or dependencies.

---

# 2. CORE APPLICATION FEATURES

## A. Authentication and Authorization
- User registration (`POST /api/v1/auth/register`)
- User login (`POST /api/v1/auth/login`)
- JWT access tokens
- Secure password hashing (`bcrypt`)
- Current authenticated user endpoint (`GET /api/v1/auth/me`)
- Protected routes & user-specific data access
- Proper authentication error handling
- Never store plain-text passwords

## B. Stock Market Data Management
- Search stocks by symbol and company name
- Retrieve current stock quotes
- Retrieve historical stock prices (daily, weekly, monthly where supported)
- Display stock details including company name, exchange, and currency
- Store historical price records in PostgreSQL
- Cache frequently requested stock quotes using Redis
- Implement API rate-limit handling and retries
- Use yfinance initially as a modular provider behind an abstract interface
- Never fabricate stock prices; handle unavailable symbols and provider failures cleanly; clearly distinguish delayed or cached data from live market data

## C. Virtual Portfolio Management
- Create multiple portfolios
- Simulated buy and sell transactions
- View portfolio holdings & available quantity of each stock
- Calculate average purchase price, total invested amount, current portfolio value, realized P&L, unrealized P&L, overall portfolio returns
- Atomic transaction validation; never allow selling more shares than owned
- Use PostgreSQL `NUMERIC`/`DECIMAL` for monetary calculations; avoid floating-point arithmetic for financial values

## D. Watchlist Management
- Create multiple watchlists
- Add and remove stocks from watchlists
- View all watched stocks and retrieve current prices
- Prevent duplicate stocks in the same watchlist

## E. Automated Price Alert Engine
- Above-price and below-price alerts
- Active/inactive alert states
- Background alert monitoring using Celery workers + periodic scheduling using Celery Beat
- Alert execution logs & duplicate-trigger prevention
- Email notification integration (Resend or SMTP via configurable environment variables)

## F. Technical Indicator Engine
- Pandas and NumPy implementations of:
  - Simple Moving Average (SMA)
  - Exponential Moving Average (EMA)
  - Relative Strength Index (RSI)
  - Moving Average Convergence Divergence (MACD)
  - Daily percentage change
  - Historical volatility
- Reusable calculation services, validating sufficient historical data
- Do not present technical indicators as guaranteed investment signals

## G. Portfolio Performance Analytics
- Portfolio performance over time, daily portfolio returns, total return percentage
- Asset allocation, best and worst performing holdings, portfolio concentration analysis, historical portfolio valuation
- Accurate calculations with clearly documented assumptions

## H. Historical Strategy Backtesting
- Simple strategies (e.g., Moving average crossover, SMA 20 / SMA 50 crossover)
- Metrics: initial capital, final capital, total return, number of trades, winning trades, losing trades, maximum drawdown
- Avoid look-ahead bias; state clearly that backtesting results do not guarantee future performance

---

# 3. DATABASE DESIGN

PostgreSQL + SQLAlchemy 2.0 tables:
1. `users`
2. `stocks`
3. `portfolios`
4. `transactions`
5. `portfolio_holdings` (derived holdings model maintained atomically with transactions)
6. `watchlists`
7. `watchlist_stocks`
8. `price_history`
9. `price_alerts`
10. `alert_logs`
11. `portfolio_snapshots`

Requirements:
- Proper primary keys and foreign keys, unique constraints, indexes for frequently queried fields
- `created_at` and `updated_at` timestamps
- Appropriate cascade deletions
- `DECIMAL`/`NUMERIC` types for financial data
- Alembic migrations
- Atomic transaction processing and documented holdings/balance calculation

---

# 4. API DESIGN

- Auth: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- Stocks: `GET /api/v1/stocks/search`, `GET /api/v1/stocks/{symbol}`, `GET /api/v1/stocks/{symbol}/quote`, `GET /api/v1/stocks/{symbol}/history`, `GET /api/v1/stocks/{symbol}/indicators`
- Portfolios: `POST /api/v1/portfolios`, `GET /api/v1/portfolios`, `GET /api/v1/portfolios/{portfolio_id}`, `DELETE /api/v1/portfolios/{portfolio_id}`, `GET /api/v1/portfolios/{portfolio_id}/holdings`, `GET /api/v1/portfolios/{portfolio_id}/performance`, `GET /api/v1/portfolios/{portfolio_id}/analytics`
- Transactions: `POST /api/v1/portfolios/{portfolio_id}/transactions/buy`, `POST /api/v1/portfolios/{portfolio_id}/transactions/sell`, `GET /api/v1/portfolios/{portfolio_id}/transactions`
- Watchlists: `POST /api/v1/watchlists`, `GET /api/v1/watchlists`, `POST /api/v1/watchlists/{watchlist_id}/stocks`, `DELETE /api/v1/watchlists/{watchlist_id}/stocks/{symbol}`
- Alerts: `POST /api/v1/alerts`, `GET /api/v1/alerts`, `PATCH /api/v1/alerts/{alert_id}`, `DELETE /api/v1/alerts/{alert_id}`, `GET /api/v1/alerts/{alert_id}/logs`
- Backtesting: `POST /api/v1/backtests`, `GET /api/v1/backtests/{backtest_id}`

---

# 5. PROJECT ARCHITECTURE

```
app/
    main.py
    core/
        config.py
        security.py
        database.py
        redis.py
        exceptions.py
    models/
        user.py
        stock.py
        portfolio.py
        transaction.py
        watchlist.py
        price_history.py
        alert.py
        portfolio_snapshot.py
    schemas/
        auth.py
        user.py
        stock.py
        portfolio.py
        transaction.py
        watchlist.py
        alert.py
        analytics.py
        backtest.py
    api/
        dependencies.py
        v1/
            router.py
            endpoints/
                auth.py
                stocks.py
                portfolios.py
                transactions.py
                watchlists.py
                alerts.py
                analytics.py
                backtests.py
    services/
        auth_service.py
        stock_service.py
        portfolio_service.py
        transaction_service.py
        watchlist_service.py
        alert_service.py
        analytics_service.py
        indicator_service.py
        backtest_service.py
    repositories/
        user_repository.py
        stock_repository.py
        portfolio_repository.py
    workers/
        celery_app.py
        tasks.py
        scheduler.py
    providers/
        base.py
        yfinance_provider.py
tests/
alembic/
scripts/
docker-compose.yml
Dockerfile
requirements.txt
.env.example
.gitignore
README.md
```

---

# 6. IMPLEMENTATION ORDER

- **PHASE 1**: Project structure, configuration, FastAPI setup, PostgreSQL connection, SQLAlchemy models, Alembic and Docker infrastructure.
- **PHASE 2**: Authentication, JWT, user registration, login, authorization and protected routes.
- **PHASE 3**: Stock provider integration, stock search, current quotes, historical prices and Redis caching.
- **PHASE 4**: Portfolio management, buy/sell transaction processing, holdings and accurate P&L calculations.
- **PHASE 5**: Watchlists, price alerts, Celery, Redis workers and email notifications.
- **PHASE 6**: Technical indicators, portfolio analytics, historical backtesting and portfolio snapshots.
- **PHASE 7**: Automated tests, error handling, security improvements, Docker verification and complete README documentation.
