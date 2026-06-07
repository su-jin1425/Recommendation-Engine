from app.retrieval.faiss_index import NumpyVectorIndex


def test_vector_index_returns_nearest_items() -> None:
    index = NumpyVectorIndex(dimensions=3)
    index.add("a", [1.0, 0.0, 0.0])
    index.add("b", [0.0, 1.0, 0.0])
    index.add("c", [0.8, 0.2, 0.0])

    results = index.search([1.0, 0.0, 0.0], top_k=2)

    assert [result.item_id for result in results] == ["a", "c"]

