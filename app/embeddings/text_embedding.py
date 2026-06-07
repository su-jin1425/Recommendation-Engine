from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Iterable

Vector = list[float]


class HashingTextEmbedder:
    """Deterministic local embedding baseline used for tests and demos.

    Production deployments can replace this class with a TensorFlow, PyTorch,
    or sentence-transformer encoder without changing retrieval contracts.
    """

    def __init__(self, dimensions: int = 64) -> None:
        if dimensions <= 0:
            raise ValueError("dimensions must be positive")
        self.dimensions = dimensions

    def embed(self, text: str) -> Vector:
        vector = [0.0] * self.dimensions
        for token in self._tokens(text):
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            bucket = int.from_bytes(digest[:4], "big") % self.dimensions
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[bucket] += sign
        return self._normalize(vector)

    def embed_many(self, texts: Iterable[str]) -> list[Vector]:
        return [self.embed(text) for text in texts]

    @staticmethod
    def _tokens(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    @staticmethod
    def _normalize(vector: Vector) -> Vector:
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]

