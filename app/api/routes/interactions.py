from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import ApplicationServices, get_current_user, get_recommendation_service, get_services
from app.models.domain import InteractionType, User
from app.schemas.recommendations import InteractionCreateRequest, InteractionResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("", response_model=InteractionResponse)
async def create_interaction(
    request: InteractionCreateRequest,
    service: RecommendationService = Depends(get_recommendation_service),
    current_user: User = Depends(get_current_user),
) -> InteractionResponse:
    user_id = request.user_id
    if current_user.id != request.user_id and "admin" not in current_user.roles:
        user_id = current_user.id
    interaction = await service.add_interaction(
        user_id=user_id,
        product_id=request.product_id,
        interaction_type=InteractionType(request.interaction_type),
        interaction_score=request.interaction_score,
    )
    return InteractionResponse(
        id=interaction.id,
        user_id=interaction.user_id,
        product_id=interaction.product_id,
        interaction_type=interaction.interaction_type.value,
        interaction_score=interaction.interaction_score,
        created_at=interaction.created_at,
    )


@router.get("/{user_id}", response_model=list[InteractionResponse])
async def list_interactions(
    user_id: str,
    services: ApplicationServices = Depends(get_services),
    current_user: User = Depends(get_current_user),
) -> list[InteractionResponse]:
    if current_user.id != user_id and "admin" not in current_user.roles and "analyst" not in current_user.roles:
        return []
    return [
        InteractionResponse(
            id=interaction.id,
            user_id=interaction.user_id,
            product_id=interaction.product_id,
            interaction_type=interaction.interaction_type.value,
            interaction_score=interaction.interaction_score,
            created_at=interaction.created_at,
        )
        for interaction in services.repository.list_user_interactions(user_id)
    ]
