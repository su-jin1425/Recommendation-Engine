from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class RecommendationResponse(BaseModel):
    user_id: str
    item_id: str
    score: float
    reason: str
    components: dict[str, float]
    generated_at: datetime


class RecommendationListResponse(BaseModel):
    items: list[RecommendationResponse]


class RefreshRequest(BaseModel):
    user_id: str | None = None


class InteractionCreateRequest(BaseModel):
    user_id: str = Field(min_length=1)
    product_id: str = Field(min_length=1)
    interaction_type: str = Field(pattern="^(view|click|purchase|search|cart)$")
    interaction_score: float = Field(ge=0.0, le=1.0)


class InteractionResponse(BaseModel):
    id: str
    user_id: str
    product_id: str
    interaction_type: str
    interaction_score: float
    created_at: datetime

