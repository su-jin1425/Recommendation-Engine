from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import numpy as np


@dataclass(frozen=True, slots=True)
class SearchResult:
    item_id: str
    score: float


class VectorIndex(Protocol):
    def add(self, item_id: str, vector: list[float]) -> None:
        ...

    def search(self, query_vector: list[float], top_k: int) -> list[SearchResult]:
        ...


class NumpyVectorIndex:
    """In-process cosine similarity fallback for local development and tests."""

    def __init__(self, dimensions: int) -> None:
        self.dimensions = dimensions
        self._item_ids: list[str] = []
        self._vectors: list[np.ndarray] = []

    def add(self, item_id: str, vector: list[float]) -> None:
        self._validate(vector)
        self._item_ids.append(item_id)
        self._vectors.append(np.array(vector, dtype=np.float32))

    def search(self, query_vector: list[float], top_k: int) -> list[SearchResult]:
        self._validate(query_vector)
        if top_k <= 0 or not self._vectors:
            return []
        query = np.array(query_vector, dtype=np.float32)
        matrix = np.vstack(self._vectors)
        scores = matrix @ query
        best = np.argsort(scores)[::-1][:top_k]
        return [
            SearchResult(item_id=self._item_ids[index], score=float(scores[index]))
            for index in best
        ]

    def _validate(self, vector: list[float]) -> None:
        if len(vector) != self.dimensions:
            raise ValueError(f"expected vector with {self.dimensions} dimensions")


class FaissVectorIndex:
    """FAISS-backed inner-product index with a NumPy fallback.

    Vectors are expected to be normalized before indexing so inner product maps
    to cosine similarity. If faiss-cpu is not installed, this object preserves
    the same interface through NumpyVectorIndex.
    """

    def __init__(self, dimensions: int) -> None:
        self.dimensions = dimensions
        self._item_ids: list[str] = []
        self._fallback = NumpyVectorIndex(dimensions)
        try:
            import faiss  # type: ignore
        except ImportError:
            self._faiss = None
            self._index = None
        else:
            self._faiss = faiss
            self._index = faiss.IndexFlatIP(dimensions)

    @property
    def uses_faiss(self) -> bool:
        return self._index is not None

    def add(self, item_id: str, vector: list[float]) -> None:
        if len(vector) != self.dimensions:
            raise ValueError(f"expected vector with {self.dimensions} dimensions")
        self._item_ids.append(item_id)
        self._fallback.add(item_id, vector)
        if self._index is not None:
            row = np.array([vector], dtype=np.float32)
            self._index.add(row)

    def search(self, query_vector: list[float], top_k: int) -> list[SearchResult]:
        if self._index is None:
            return self._fallback.search(query_vector, top_k)
        if top_k <= 0 or not self._item_ids:
            return []
        row = np.array([query_vector], dtype=np.float32)
        scores, indices = self._index.search(row, min(top_k, len(self._item_ids)))
        results: list[SearchResult] = []
        for score, index in zip(scores[0], indices[0], strict=False):
            if index < 0:
                continue
            results.append(SearchResult(item_id=self._item_ids[index], score=float(score)))
        return results

