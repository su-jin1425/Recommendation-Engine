from __future__ import annotations

from app.models.domain import Recommendation
from app.recommendation.hybrid import HybridRecommendationEngine


def batch_recommend(
    engine: HybridRecommendationEngine,
    user_ids: list[str],
    *,
    top_k: int = 10,
) -> dict[str, list[Recommendation]]:
    return {
        user_id: engine.recommend_for_user(user_id, top_k=top_k)
        for user_id in user_ids
    }

