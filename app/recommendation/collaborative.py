from __future__ import annotations

from collections import defaultdict

from app.models.domain import Interaction


class ItemCollaborativeFilter:
    """Lightweight item-item collaborative filter over implicit feedback."""

    def __init__(self) -> None:
        self._item_scores_by_user: dict[str, dict[str, float]] = {}
        self._neighbors: dict[str, dict[str, float]] = defaultdict(dict)

    def fit(self, interactions: list[Interaction]) -> None:
        by_user: dict[str, dict[str, float]] = defaultdict(dict)
        for interaction in interactions:
            by_user[interaction.user_id][interaction.product_id] = max(
                by_user[interaction.user_id].get(interaction.product_id, 0.0),
                interaction.interaction_score,
            )
        self._item_scores_by_user = dict(by_user)
        self._neighbors = self._build_neighbors(by_user)

    def score_for_user(self, user_id: str, candidate_item_id: str) -> float:
        seen = self._item_scores_by_user.get(user_id, {})
        if not seen or candidate_item_id in seen:
            return 0.0
        score = 0.0
        for seen_item_id, interaction_score in seen.items():
            score += self._neighbors.get(seen_item_id, {}).get(candidate_item_id, 0.0) * interaction_score
        return min(score, 1.0)

    def seen_items(self, user_id: str) -> set[str]:
        return set(self._item_scores_by_user.get(user_id, {}))

    @staticmethod
    def _build_neighbors(
        by_user: dict[str, dict[str, float]],
    ) -> dict[str, dict[str, float]]:
        item_users: dict[str, dict[str, float]] = defaultdict(dict)
        for user_id, items in by_user.items():
            for item_id, score in items.items():
                item_users[item_id][user_id] = score

        item_norms = {
            item_id: sum(score * score for score in users.values()) ** 0.5
            for item_id, users in item_users.items()
        }
        neighbors: dict[str, dict[str, float]] = defaultdict(dict)
        item_ids = list(item_users)
        for left in item_ids:
            for right in item_ids:
                if left == right:
                    continue
                shared_users = set(item_users[left]).intersection(item_users[right])
                if not shared_users:
                    continue
                numerator = sum(item_users[left][user_id] * item_users[right][user_id] for user_id in shared_users)
                denominator = item_norms[left] * item_norms[right]
                if denominator:
                    neighbors[left][right] = numerator / denominator
        return neighbors

