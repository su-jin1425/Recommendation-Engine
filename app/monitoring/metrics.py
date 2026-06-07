from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class MetricsRegistry:
    recommendation_latency_seconds: list[float]
    cache_hits: int = 0
    cache_misses: int = 0

    def record_recommendation_latency(self, value: float) -> None:
        self.recommendation_latency_seconds.append(value)

    def record_cache_hit(self) -> None:
        self.cache_hits += 1

    def record_cache_miss(self) -> None:
        self.cache_misses += 1

    def snapshot(self) -> dict[str, float]:
        count = len(self.recommendation_latency_seconds)
        average_latency = sum(self.recommendation_latency_seconds) / count if count else 0.0
        total_cache = self.cache_hits + self.cache_misses
        cache_hit_ratio = self.cache_hits / total_cache if total_cache else 0.0
        return {
            "recommendation_latency_seconds_avg": round(average_latency, 6),
            "cache_hits": float(self.cache_hits),
            "cache_misses": float(self.cache_misses),
            "cache_hit_ratio": round(cache_hit_ratio, 6),
        }


metrics = MetricsRegistry(recommendation_latency_seconds=[])


def prometheus_text() -> str:
    snapshot = metrics.snapshot()
    lines = []
    for name, value in snapshot.items():
        lines.append(f"# TYPE {name} gauge")
        lines.append(f"{name} {value}")
    return "\n".join(lines) + "\n"

