from scripts.benchmark_latency import run as run_latency
from scripts.benchmark_relevance import run as run_relevance


def test_benchmark_harnesses_return_metrics() -> None:
    relevance = run_relevance(k=2)
    latency = run_latency(iterations=3, top_k=2)

    assert "precision_at_k" in relevance
    assert relevance["precision_at_k"] >= 0.0
    assert latency["avg_latency_ms"] >= 0.0

