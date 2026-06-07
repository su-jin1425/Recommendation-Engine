from __future__ import annotations

import argparse
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def precision_at_k(recommended: list[str], relevant: set[str], k: int) -> float:
    if k <= 0:
        return 0.0
    top_items = recommended[:k]
    return sum(1 for item_id in top_items if item_id in relevant) / k


def run(k: int) -> dict[str, float]:
    from app.recommendation.hybrid import HybridRecommendationEngine
    from app.services.bootstrap import build_demo_repository

    repository = build_demo_repository()
    engine = HybridRecommendationEngine()
    engine.fit(repository.list_products(), repository.list_interactions())
    relevance_sets = {
        "u1": {"p2", "p5"},
        "u2": {"p1", "p4"},
    }
    scores = []
    for user_id, relevant_items in relevance_sets.items():
        recommendations = engine.recommend_for_user(user_id, top_k=k)
        scores.append(precision_at_k([item.item_id for item in recommendations], relevant_items, k))
    return {"precision_at_k": mean(scores)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark recommendation relevance on a labeled fixture.")
    parser.add_argument("--k", type=int, default=3)
    args = parser.parse_args()
    result = run(args.k)
    print(result)


if __name__ == "__main__":
    main()
