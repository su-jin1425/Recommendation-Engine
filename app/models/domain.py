from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


class InteractionType(StrEnum):
    VIEW = "view"
    CLICK = "click"
    PURCHASE = "purchase"
    SEARCH = "search"
    CART = "cart"


@dataclass(frozen=True, slots=True)
class User:
    id: str
    name: str
    email: str
    roles: tuple[str, ...] = ("user",)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class Product:
    id: str
    title: str
    category: str
    description: str
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def text(self) -> str:
        tags = self.metadata.get("tags", [])
        if isinstance(tags, list):
            tag_text = " ".join(str(tag) for tag in tags)
        else:
            tag_text = str(tags)
        return f"{self.title} {self.category} {self.description} {tag_text}".strip()


@dataclass(frozen=True, slots=True)
class Interaction:
    id: str
    user_id: str
    product_id: str
    interaction_type: InteractionType
    interaction_score: float
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, slots=True)
class Recommendation:
    user_id: str
    item_id: str
    score: float
    reason: str
    components: dict[str, float]
    generated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

