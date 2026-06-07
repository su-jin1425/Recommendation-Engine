from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import InteractionRecord, ProductRecord
from app.models.domain import Interaction, InteractionType, Product


class PostgresRecommendationRepository:
    """PostgreSQL repository for production persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_products(self) -> list[Product]:
        rows = (await self.session.execute(select(ProductRecord))).scalars().all()
        return [
            Product(
                id=row.id,
                title=row.title,
                category=row.category,
                description=row.description,
                metadata=row.product_metadata,
                created_at=row.created_at,
            )
            for row in rows
        ]

    async def list_interactions(self) -> list[Interaction]:
        rows = (await self.session.execute(select(InteractionRecord))).scalars().all()
        return [
            Interaction(
                id=row.id,
                user_id=row.user_id,
                product_id=row.product_id,
                interaction_type=InteractionType(row.interaction_type),
                interaction_score=row.interaction_score,
                created_at=row.created_at,
            )
            for row in rows
        ]

    async def save_interaction(self, interaction: Interaction) -> None:
        self.session.add(
            InteractionRecord(
                id=interaction.id,
                user_id=interaction.user_id,
                product_id=interaction.product_id,
                interaction_type=interaction.interaction_type.value,
                interaction_score=interaction.interaction_score,
                created_at=interaction.created_at,
            )
        )
        await self.session.commit()

