from __future__ import annotations

from app.worker import celery_app

if celery_app is not None:

    @celery_app.task(name="recommendations.refresh")
    def refresh_recommendations() -> dict[str, str]:
        return {"status": "queued_refresh_placeholder"}

