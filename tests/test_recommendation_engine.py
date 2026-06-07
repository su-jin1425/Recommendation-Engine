from app.recommendation.hybrid import HybridRecommendationEngine
from app.services.bootstrap import build_demo_repository


def test_hybrid_engine_excludes_seen_items() -> None:
    repository = build_demo_repository()
    engine = HybridRecommendationEngine()
    engine.fit(repository.list_products(), repository.list_interactions())

    recommendations = engine.recommend_for_user("u1", top_k=5)
    item_ids = {recommendation.item_id for recommendation in recommendations}

    assert "p1" not in item_ids
    assert "p3" not in item_ids
    assert recommendations
    assert recommendations == sorted(recommendations, key=lambda item: item.score, reverse=True)


def test_similar_items_use_vector_similarity_reason() -> None:
    repository = build_demo_repository()
    engine = HybridRecommendationEngine()
    engine.fit(repository.list_products(), repository.list_interactions())

    recommendations = engine.similar_items("p1", top_k=2)

    assert len(recommendations) == 2
    assert all(item.reason == "faiss_vector_similarity" for item in recommendations)

