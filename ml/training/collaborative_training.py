from __future__ import annotations

from app.models.domain import Interaction
from app.recommendation.collaborative import ItemCollaborativeFilter


def train_item_collaborative_filter(interactions: list[Interaction]) -> ItemCollaborativeFilter:
    model = ItemCollaborativeFilter()
    model.fit(interactions)
    return model

