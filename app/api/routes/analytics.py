from __future__ import annotations

from fastapi import APIRouter, Depends

from app.analytics.performance import AnalyticsService
from app.api.dependencies import get_analytics_service, get_current_user
from app.models.domain import User

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
async def overview(
    analytics: AnalyticsService = Depends(get_analytics_service),
    current_user: User = Depends(get_current_user),
) -> dict[str, float | int]:
    if "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return {}
    return analytics.overview().__dict__


@router.get("/engagement")
async def engagement(
    analytics: AnalyticsService = Depends(get_analytics_service),
    current_user: User = Depends(get_current_user),
) -> dict[str, float | int]:
    if "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return {}
    overview_data = analytics.overview()
    return {"average_engagement_score": overview_data.average_engagement_score}


@router.get("/recommendation-performance")
async def recommendation_performance(
    analytics: AnalyticsService = Depends(get_analytics_service),
    current_user: User = Depends(get_current_user),
) -> dict[str, float | int]:
    if "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return {}
    overview_data = analytics.overview()
    return {
        "generated_recommendations": overview_data.generated_recommendations,
        "click_through_rate": overview_data.click_through_rate,
    }

