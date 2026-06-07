from __future__ import annotations

from app.embeddings.text_embedding import HashingTextEmbedder


class TensorFlowTextEncoder:
    """TensorFlow adapter for embedding workflows.

    The default implementation keeps deterministic hashing for local demos and
    wraps it in a TensorFlow tensor when TensorFlow is installed. Production
    teams can replace `_base_embedder` with a trained Keras text model while
    preserving the `embed` contract used by retrieval.
    """

    def __init__(self, dimensions: int = 64) -> None:
        self._base_embedder = HashingTextEmbedder(dimensions=dimensions)
        try:
            import tensorflow as tf  # type: ignore
        except ImportError:
            self._tf = None
        else:
            self._tf = tf

    @property
    def dimensions(self) -> int:
        return self._base_embedder.dimensions

    @property
    def uses_tensorflow(self) -> bool:
        return self._tf is not None

    def embed(self, text: str) -> list[float]:
        vector = self._base_embedder.embed(text)
        if self._tf is None:
            return vector
        tensor = self._tf.convert_to_tensor(vector, dtype=self._tf.float32)
        return tensor.numpy().astype(float).tolist()

