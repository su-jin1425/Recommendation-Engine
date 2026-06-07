from __future__ import annotations

from app.core.config import get_settings

settings = get_settings()

try:
    from celery import Celery
except ImportError:
    celery_app = None
else:
    celery_app = Celery(
        "recommendation_engine",
        broker=settings.redis_url,
        backend=settings.redis_url,
    )
    celery_app.conf.update(task_serializer="json", result_serializer="json", accept_content=["json"])

