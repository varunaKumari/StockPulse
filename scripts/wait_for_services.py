"""Startup script that waits until PostgreSQL and Redis are reachable."""

import logging
import sys
import time

from app.core.config import configure_logging
from app.core.database import check_db_connection
from app.core.redis import check_redis_connection

logger = logging.getLogger(__name__)


def wait_for_dependencies(max_attempts: int = 30, delay_seconds: float = 2.0) -> None:
    """Block until both PostgreSQL and Redis respond or exit with non-zero status."""
    configure_logging("INFO")
    for attempt in range(1, max_attempts + 1):
        db_ready = check_db_connection()
        redis_ready = check_redis_connection()
        if db_ready and redis_ready:
            logger.info("PostgreSQL and Redis are ready (attempt %d).", attempt)
            return
        logger.info(
            "Waiting for dependencies (attempt %d/%d): postgres=%s redis=%s",
            attempt,
            max_attempts,
            db_ready,
            redis_ready,
        )
        time.sleep(delay_seconds)

    logger.error("Dependencies did not become ready in time.")
    sys.exit(1)


if __name__ == "__main__":
    wait_for_dependencies()
