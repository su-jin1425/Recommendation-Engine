from __future__ import annotations

from app.recommendation.ranking import HybridRanker, RankingWeights


class PyTorchHybridRanker:
    """PyTorch adapter for learned ranking experiments.

    If PyTorch is installed, a single linear layer can be trained over the four
    recommendation components. Without PyTorch, this adapter delegates to the
    deterministic weighted ranker so local tests remain lightweight.
    """

    def __init__(self) -> None:
        try:
            import torch  # type: ignore
        except ImportError:
            self._torch = None
            self._model = None
        else:
            self._torch = torch
            self._model = torch.nn.Linear(4, 1)
        self._fallback = HybridRanker(RankingWeights())

    @property
    def uses_pytorch(self) -> bool:
        return self._torch is not None and self._model is not None

    def score(
        self,
        *,
        vector_similarity: float,
        collaborative: float,
        popularity: float,
        engagement: float,
    ) -> tuple[float, dict[str, float]]:
        components = {
            "vector_similarity": max(vector_similarity, 0.0),
            "collaborative": max(collaborative, 0.0),
            "popularity": max(popularity, 0.0),
            "engagement": max(engagement, 0.0),
        }
        if not self.uses_pytorch:
            return self._fallback.score(**components)
        tensor = self._torch.tensor(
            [
                [
                    components["vector_similarity"],
                    components["collaborative"],
                    components["popularity"],
                    components["engagement"],
                ]
            ],
            dtype=self._torch.float32,
        )
        score = float(self._torch.sigmoid(self._model(tensor)).detach().numpy()[0][0])
        return score, components

