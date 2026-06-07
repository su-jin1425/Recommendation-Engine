from __future__ import annotations

from dataclasses import dataclass

from app.repositories.memory import InMemoryRecommendationRepository


@dataclass(frozen=True, slots=True)
class AnalyticsOverview:
    users: int
    products: int
    interactions: int
    generated_recommendations: int
    click_through_rate: float
    average_engagement_score: float


class AnalyticsService:
    def __init__(self, repository: InMemoryRecommendationRepository) -> None:
        self.repository = repository

    def overview(self) -> AnalyticsOverview:
        interactions = self.repository.interactions
        click_count = sum(1 for item in interactions if item.interaction_type.value == "click")
        ctr = click_count / len(interactions) if interactions else 0.0
        engagement_values = [
            float(product.metadata.get("engagement_score", 0.0))
            for product in self.repository.products.values()
        ]
        avg_engagement = sum(engagement_values) / len(engagement_values) if engagement_values else 0.0
        return AnalyticsOverview(
            users=len(self.repository.users),
            products=len(self.repository.products),
            interactions=len(interactions),
            generated_recommendations=len(self.repository.recommendations),
            click_through_rate=round(ctr, 6),
            average_engagement_score=round(avg_engagement, 6),
        )

