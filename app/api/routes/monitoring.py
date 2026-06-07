from __future__ import annotations

from fastapi import APIRouter, Response

from app.monitoring.metrics import metrics, prometheus_text

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "recommendation-engine"}


@router.get("/metrics")
async def monitoring_metrics() -> Response:
    return Response(content=prometheus_text(), media_type="text/plain; version=0.0.4")


@router.get("/performance")
async def performance() -> dict[str, float]:
    return metrics.snapshot()
