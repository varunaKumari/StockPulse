"""FastAPI application factory and entrypoint."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import configure_logging, get_settings
from app.core.database import check_db_connection, engine
from app.core.exceptions import register_exception_handlers
from app.core.redis import check_redis_connection, get_redis_client

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown lifecycle for database and Redis pools."""
    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info("Starting %s v%s (%s)", settings.app_name, settings.app_version, settings.environment)
    yield
    logger.info("Shutting down %s", settings.app_name)
    try:
        get_redis_client().close()
    except Exception:
        logger.debug("Redis client close skipped during shutdown", exc_info=True)
    engine.dispose()


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "StockPulse – Stock Market Intelligence & Virtual Portfolio Analytics Platform. "
            "Provides market data caching, virtual portfolio tracking, watchlists, automated "
            "price alerts, technical indicators, portfolio analytics, and historical backtesting."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    register_exception_handlers(application)
    application.include_router(api_router, prefix=settings.api_v1_prefix)

    @application.get("/health", tags=["Health"])
    def health_check() -> dict[str, str]:
        """Liveness probe confirming the API process is running."""
        return {
            "status": "ok",
            "service": settings.app_name,
            "version": settings.app_version,
        }

    @application.get("/ready", tags=["Health"])
    def readiness_check() -> JSONResponse:
        """Readiness probe verifying PostgreSQL and Redis connectivity."""
        db_ok = check_db_connection()
        redis_ok = check_redis_connection()
        overall_ok = db_ok and redis_ok
        code = status.HTTP_200_OK if overall_ok else status.HTTP_503_SERVICE_UNAVAILABLE
        return JSONResponse(
            status_code=code,
            content={
                "status": "ready" if overall_ok else "degraded",
                "dependencies": {
                    "postgresql": "ok" if db_ok else "unavailable",
                    "redis": "ok" if redis_ok else "unavailable",
                },
            },
        )

    return application


app = create_application()
