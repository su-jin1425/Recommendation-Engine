from __future__ import annotations

from collections import defaultdict

from app.models.domain import Interaction


class PopularityModel:
    def __init__(self) -> None:
        self._scores: dict[str, float] = {}

    def fit(self, interactions: list[Interaction]) -> None:
        totals: dict[str, float] = defaultdict(float)
        for interaction in interactions:
            totals[interaction.product_id] += interaction.interaction_score
        max_score = max(totals.values(), default=1.0)
        self._scores = {
            item_id: score / max_score
            for item_id, score in totals.items()
        }

    def score(self, item_id: str) -> float:
        return self._scores.get(item_id, 0.0)

