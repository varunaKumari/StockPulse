"""Celery application configuration."""

from celery import Celery

from app.core.config import configure_logging, get_settings

settings = get_settings()
configure_logging(settings.log_level)

celery_app = Celery(
    "stockpulse",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    timezone=settings.celery_timezone,
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
)
