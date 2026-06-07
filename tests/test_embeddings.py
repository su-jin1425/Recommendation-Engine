from app.embeddings.text_embedding import HashingTextEmbedder


def test_hashing_embedder_is_deterministic_and_normalized() -> None:
    embedder = HashingTextEmbedder(dimensions=16)
    first = embedder.embed("vector search recommendation")
    second = embedder.embed("vector search recommendation")

    assert first == second
    assert len(first) == 16
    assert round(sum(value * value for value in first), 6) == 1.0

