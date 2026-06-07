from __future__ import annotations

from time import perf_counter
from uuid import uuid4

from app.models.domain import Interaction, InteractionType, Recommendation
from app.monitoring.metrics import metrics
from app.recommendation.hybrid import HybridRecommendationEngine
from app.repositories.memory import InMemoryRecommendationRepository
from app.services.cache import RecommendationCache


class RecommendationService:
    def __init__(
        self,
        *,
        repository: InMemoryRecommendationRepository,
        engine: HybridRecommendationEngine,
        cache: RecommendationCache,
    ) -> None:
        self.repository = repository
        self.engine = engine
        self.cache = cache
        self.refresh_model()

    def refresh_model(self) -> None:
        self.engine.fit(self.repository.list_products(), self.repository.list_interactions())

    async def recommend_for_user(self, user_id: str, top_k: int = 10) -> list[Recommendation]:
        cache_key = f"recommendations:user:{user_id}:top:{top_k}"
        cached = await self.cache.get(cache_key)
        if cached is not None:
            metrics.record_cache_hit()
            return cached
        metrics.record_cache_miss()
        start = perf_counter()
        recommendations = self.engine.recommend_for_user(user_id, top_k=top_k)
        metrics.record_recommendation_latency(perf_counter() - start)
        await self.cache.set(cache_key, recommendations, ttl_seconds=300)
        self.repository.save_recommendations(recommendations)
        return recommendations

    async def trending(self, top_k: int = 10) -> list[Recommendation]:
        return self.engine.trending(top_k=top_k)

    async def similar_items(self, item_id: str, top_k: int = 10) -> list[Recommendation]:
        return self.engine.similar_items(item_id=item_id, top_k=top_k)

    async def add_interaction(
        self,
        *,
        user_id: str,
        product_id: str,
        interaction_type: InteractionType,
        interaction_score: float,
    ) -> Interaction:
        interaction = Interaction(
            id=str(uuid4()),
            user_id=user_id,
            product_id=product_id,
            interaction_type=interaction_type,
            interaction_score=interaction_score,
        )
        self.repository.save_interaction(interaction)
        self.engine.add_interaction(interaction)
        return interaction

