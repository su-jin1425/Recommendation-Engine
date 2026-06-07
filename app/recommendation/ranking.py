from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RankingWeights:
    vector_similarity: float = 0.45
    collaborative: float = 0.30
    popularity: float = 0.15
    engagement: float = 0.10


class HybridRanker:
    def __init__(self, weights: RankingWeights | None = None) -> None:
        self.weights = weights or RankingWeights()

    def score(
        self,
        *,
        vector_similarity: float,
        collaborative: float,
        popularity: float,
        engagement: float,
    ) -> tuple[float, dict[str, float]]:
        components = {
            "vector_similarity": max(vector_similarity, 0.0),
            "collaborative": max(collaborative, 0.0),
            "popularity": max(popularity, 0.0),
            "engagement": max(engagement, 0.0),
        }
        final = (
            components["vector_similarity"] * self.weights.vector_similarity
            + components["collaborative"] * self.weights.collaborative
            + components["popularity"] * self.weights.popularity
            + components["engagement"] * self.weights.engagement
        )
        return final, components

