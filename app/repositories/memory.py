from __future__ import annotations

from dataclasses import dataclass, field

from app.models.domain import Interaction, Product, Recommendation, User


@dataclass(slots=True)
class InMemoryRecommendationRepository:
    users: dict[str, User] = field(default_factory=dict)
    products: dict[str, Product] = field(default_factory=dict)
    interactions: list[Interaction] = field(default_factory=list)
    recommendations: list[Recommendation] = field(default_factory=list)

    def list_products(self) -> list[Product]:
        return list(self.products.values())

    def list_interactions(self) -> list[Interaction]:
        return list(self.interactions)

    def save_interaction(self, interaction: Interaction) -> None:
        self.interactions.append(interaction)

    def list_user_interactions(self, user_id: str) -> list[Interaction]:
        return [interaction for interaction in self.interactions if interaction.user_id == user_id]

    def save_recommendations(self, recommendations: list[Recommendation]) -> None:
        self.recommendations.extend(recommendations)

