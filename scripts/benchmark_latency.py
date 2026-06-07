from __future__ import annotations

import argparse
import sys
from pathlib import Path
from statistics import mean
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def run(iterations: int, top_k: int) -> dict[str, float]:
    from app.recommendation.hybrid import HybridRecommendationEngine
    from app.services.bootstrap import build_demo_repository

    repository = build_demo_repository()
    engine = HybridRecommendationEngine()
    engine.fit(repository.list_products(), repository.list_interactions())
    timings = []
    for _ in range(iterations):
        start = perf_counter()
        engine.recommend_for_user("u1", top_k=top_k)
        timings.append(perf_counter() - start)
    return {
        "iterations": float(iterations),
        "avg_latency_ms": mean(timings) * 1000,
        "max_latency_ms": max(timings) * 1000,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark local recommendation latency.")
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--top-k", type=int, default=10)
    args = parser.parse_args()
    print(run(iterations=args.iterations, top_k=args.top_k))


if __name__ == "__main__":
    main()
