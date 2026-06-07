from __future__ import annotations

from app.models.domain import Interaction, InteractionType, Product, User
from app.repositories.memory import InMemoryRecommendationRepository


def build_demo_repository() -> InMemoryRecommendationRepository:
    products = {
        "p1": Product(
            id="p1",
            title="Neural Search Handbook",
            category="books",
            description="Practical guide to vector search, embeddings, and semantic retrieval.",
            metadata={"tags": ["ai", "search", "embeddings"], "engagement_score": 0.76},
        ),
        "p2": Product(
            id="p2",
            title="Streaming Analytics Course",
            category="courses",
            description="Real-time analytics pipelines with queues, caching, and dashboards.",
            metadata={"tags": ["analytics", "redis", "monitoring"], "engagement_score": 0.82},
        ),
        "p3": Product(
            id="p3",
            title="Deep Learning Toolkit",
            category="software",
            description="Model training utilities for TensorFlow, PyTorch, and ranking experiments.",
            metadata={"tags": ["tensorflow", "pytorch", "ml"], "engagement_score": 0.88},
        ),
        "p4": Product(
            id="p4",
            title="Database Reliability Playbook",
            category="books",
            description="PostgreSQL performance, schema design, and operational readiness.",
            metadata={"tags": ["postgresql", "reliability", "scale"], "engagement_score": 0.71},
        ),
        "p5": Product(
            id="p5",
            title="Personalization Metrics Lab",
            category="tools",
            description="Measure click-through rate, relevance, and engagement for recommendations.",
            metadata={"tags": ["metrics", "recommendations", "experimentation"], "engagement_score": 0.79},
        ),
    }
    users = {
        "u1": User(id="u1", name="Demo User", email="demo@example.com"),
        "u2": User(id="u2", name="Analyst", email="analyst@example.com", roles=("analyst",)),
    }
    interactions = [
        Interaction("i1", "u1", "p1", InteractionType.CLICK, 0.7),
        Interaction("i2", "u1", "p3", InteractionType.PURCHASE, 1.0),
        Interaction("i3", "u2", "p2", InteractionType.CLICK, 0.6),
        Interaction("i4", "u2", "p5", InteractionType.VIEW, 0.4),
        Interaction("i5", "u2", "p3", InteractionType.CLICK, 0.7),
    ]
    return InMemoryRecommendationRepository(
        users=users,
        products=products,
        interactions=interactions,
    )

