from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_current_user, get_recommendation_service
from app.models.domain import User
from app.schemas.recommendations import RecommendationListResponse, RecommendationResponse, RefreshRequest
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/trending", response_model=RecommendationListResponse)
async def trending(
    top_k: int = Query(default=10, ge=1, le=100),
    service: RecommendationService = Depends(get_recommendation_service),
) -> RecommendationListResponse:
    recommendations = await service.trending(top_k=top_k)
    return RecommendationListResponse(items=[RecommendationResponse(**item.__dict__) for item in recommendations])


@router.get("/similar/{item_id}", response_model=RecommendationListResponse)
async def similar_items(
    item_id: str,
    top_k: int = Query(default=10, ge=1, le=100),
    service: RecommendationService = Depends(get_recommendation_service),
) -> RecommendationListResponse:
    recommendations = await service.similar_items(item_id=item_id, top_k=top_k)
    return RecommendationListResponse(items=[RecommendationResponse(**item.__dict__) for item in recommendations])


@router.post("/refresh", response_model=dict[str, str])
async def refresh_recommendations(
    request: RefreshRequest,
    service: RecommendationService = Depends(get_recommendation_service),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    if "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return {"status": "forbidden"}
    service.refresh_model()
    return {"status": "refreshed", "user_id": request.user_id or "all"}


@router.get("/{user_id}", response_model=RecommendationListResponse)
async def recommendations_for_user(
    user_id: str,
    top_k: int = Query(default=10, ge=1, le=100),
    service: RecommendationService = Depends(get_recommendation_service),
    current_user: User = Depends(get_current_user),
) -> RecommendationListResponse:
    if current_user.id != user_id and "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return RecommendationListResponse(items=[])
    recommendations = await service.recommend_for_user(user_id=user_id, top_k=top_k)
    return RecommendationListResponse(items=[RecommendationResponse(**item.__dict__) for item in recommendations])
