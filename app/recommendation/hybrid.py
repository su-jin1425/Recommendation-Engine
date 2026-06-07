from __future__ import annotations

from app.embeddings.text_embedding import HashingTextEmbedder
from app.models.domain import Interaction, Product, Recommendation
from app.recommendation.collaborative import ItemCollaborativeFilter
from app.recommendation.popularity import PopularityModel
from app.recommendation.ranking import HybridRanker
from app.retrieval.faiss_index import FaissVectorIndex


class HybridRecommendationEngine:
    """Hybrid recommendation orchestrator.

    Retrieval is embedding based, collaborative scores come from implicit user
    feedback, and final ranking combines vector, collaborative, popularity, and
    metadata engagement signals.
    """

    def __init__(
        self,
        *,
        embedder: HashingTextEmbedder | None = None,
        index: FaissVectorIndex | None = None,
        ranker: HybridRanker | None = None,
    ) -> None:
        self.embedder = embedder or HashingTextEmbedder()
        self.index = index or FaissVectorIndex(self.embedder.dimensions)
        self.ranker = ranker or HybridRanker()
        self._products: dict[str, Product] = {}
        self._vectors: dict[str, list[float]] = {}
        self._collaborative = ItemCollaborativeFilter()
        self._popularity = PopularityModel()
        self._interactions: list[Interaction] = []

    def fit(self, products: list[Product], interactions: list[Interaction]) -> None:
        self._products = {product.id: product for product in products}
        self._interactions = list(interactions)
        self.index = FaissVectorIndex(self.embedder.dimensions)
        self._vectors = {}
        for product in products:
            vector = self.embedder.embed(product.text)
            self._vectors[product.id] = vector
            self.index.add(product.id, vector)
        self._collaborative.fit(interactions)
        self._popularity.fit(interactions)

    def recommend_for_user(self, user_id: str, top_k: int = 10) -> list[Recommendation]:
        seen = self._collaborative.seen_items(user_id)
        profile_vector = self._user_profile_vector(user_id)
        if profile_vector is None:
            return self.trending(user_id=user_id, top_k=top_k)

        retrieval_results = self.index.search(profile_vector, top_k=max(top_k * 4, top_k))
        ranked: list[Recommendation] = []
        for result in retrieval_results:
            if result.item_id in seen:
                continue
            product = self._products[result.item_id]
            final_score, components = self.ranker.score(
                vector_similarity=result.score,
                collaborative=self._collaborative.score_for_user(user_id, result.item_id),
                popularity=self._popularity.score(result.item_id),
                engagement=float(product.metadata.get("engagement_score", 0.0)),
            )
            ranked.append(
                Recommendation(
                    user_id=user_id,
                    item_id=result.item_id,
                    score=round(final_score, 6),
                    reason="hybrid_vector_collaborative_rank",
                    components=components,
                )
            )
        ranked.sort(key=lambda recommendation: recommendation.score, reverse=True)
        return ranked[:top_k]

    def similar_items(self, item_id: str, top_k: int = 10) -> list[Recommendation]:
        if item_id not in self._vectors:
            return []
        results = self.index.search(self._vectors[item_id], top_k=top_k + 1)
        recommendations: list[Recommendation] = []
        for result in results:
            if result.item_id == item_id:
                continue
            final_score, components = self.ranker.score(
                vector_similarity=result.score,
                collaborative=0.0,
                popularity=self._popularity.score(result.item_id),
                engagement=float(self._products[result.item_id].metadata.get("engagement_score", 0.0)),
            )
            recommendations.append(
                Recommendation(
                    user_id="similarity",
                    item_id=result.item_id,
                    score=round(final_score, 6),
                    reason="faiss_vector_similarity",
                    components=components,
                )
            )
        return recommendations[:top_k]

    def trending(self, *, user_id: str = "anonymous", top_k: int = 10) -> list[Recommendation]:
        scored: list[Recommendation] = []
        for product in self._products.values():
            popularity = self._popularity.score(product.id)
            engagement = float(product.metadata.get("engagement_score", 0.0))
            final_score, components = self.ranker.score(
                vector_similarity=0.0,
                collaborative=0.0,
                popularity=popularity,
                engagement=engagement,
            )
            scored.append(
                Recommendation(
                    user_id=user_id,
                    item_id=product.id,
                    score=round(final_score, 6),
                    reason="trending_popularity_engagement",
                    components=components,
                )
            )
        scored.sort(key=lambda recommendation: recommendation.score, reverse=True)
        return scored[:top_k]

    def add_interaction(self, interaction: Interaction) -> None:
        self._interactions.append(interaction)
        self._collaborative.fit(self._interactions)
        self._popularity.fit(self._interactions)

    def _user_profile_vector(self, user_id: str) -> list[float] | None:
        weighted_vectors: list[tuple[list[float], float]] = []
        for interaction in self._interactions:
            if interaction.user_id != user_id:
                continue
            vector = self._vectors.get(interaction.product_id)
            if vector is not None:
                weighted_vectors.append((vector, interaction.interaction_score))
        if not weighted_vectors:
            return None
        total_weight = sum(weight for _, weight in weighted_vectors)
        if total_weight <= 0:
            return None
        dimensions = self.embedder.dimensions
        profile = [0.0] * dimensions
        for vector, weight in weighted_vectors:
            for index, value in enumerate(vector):
                profile[index] += value * weight / total_weight
        return self.embedder._normalize(profile)

