from __future__ import annotations

import json
from dataclasses import asdict
from typing import Protocol

from app.models.domain import Recommendation


class RecommendationCache(Protocol):
    async def get(self, key: str) -> list[Recommendation] | None:
        ...

    async def set(self, key: str, recommendations: list[Recommendation], ttl_seconds: int) -> None:
        ...


class InMemoryRecommendationCache:
    def __init__(self) -> None:
        self._items: dict[str, list[Recommendation]] = {}

    async def get(self, key: str) -> list[Recommendation] | None:
        return self._items.get(key)

    async def set(self, key: str, recommendations: list[Recommendation], ttl_seconds: int) -> None:
        self._items[key] = recommendations


class RedisRecommendationCache:
    def __init__(self, redis_url: str) -> None:
        self.redis_url = redis_url
        self._client = None

    async def _redis(self):
        if self._client is None:
            import redis.asyncio as redis

            self._client = redis.from_url(self.redis_url, decode_responses=True)
        return self._client

    async def get(self, key: str) -> list[Recommendation] | None:
        client = await self._redis()
        raw_value = await client.get(key)
        if not raw_value:
            return None
        payload = json.loads(raw_value)
        return [Recommendation(**item) for item in payload]

    async def set(self, key: str, recommendations: list[Recommendation], ttl_seconds: int) -> None:
        client = await self._redis()
        payload = json.dumps([asdict(recommendation) for recommendation in recommendations], default=str)
        await client.setex(key, ttl_seconds, payload)

