"""Redis client factory and connectivity utilities."""

from functools import lru_cache

import redis

from app.core.config import get_settings


@lru_cache
def get_redis_client() -> redis.Redis:
    """Return a pooled Redis client configured from settings."""
    settings = get_settings()
    return redis.Redis.from_url(
        settings.effective_redis_url,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
        health_check_interval=30,
    )


def check_redis_connection(client: redis.Redis | None = None) -> bool:
    """Check whether Redis responds to PING."""
    redis_client = client or get_redis_client()
    try:
        return bool(redis_client.ping())
    except Exception:
        return False
