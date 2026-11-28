from dataclasses import dataclass
from random import Random

from app.modules.customer.generator import Customer


@dataclass(frozen=True)
class Store:
    id: str
    region: str
    product: str
    performance: float
    trend: float = 0.0
    marketing: int = 0


@dataclass(frozen=True)
class Allocation:
    store: Store | None
    strategy: str
    candidate_count: int
    reallocated_from: str | None = None


def bounded(value: float, low: float = 0.0, high: float = 1.0):
    return min(high, max(low, value))


def performance_score(
    revenue: int, visits: int, purchases: int, satisfaction: float, return_rate: float
):
    conversion = (purchases + 2) / (visits + 4)
    revenue_component = bounded(revenue / (max(1, visits) * 20))
    return bounded(
        0.25 * revenue_component
        + 0.4 * conversion
        + 0.25 * satisfaction
        + 0.1 * return_rate
    )


def allocate(npc: Customer, stores: list[Store], weights: dict[str, int], rng: Random):
    candidates = sorted(
        (s for s in stores if s.region == npc.region and s.product == npc.need),
        key=lambda s: s.id,
    )
    strategy = rng.choices(list(weights), weights=list(weights.values()))[0]
    if not candidates:
        return Allocation(None, strategy, 0)
    if strategy == "revenue":
        weights_by_store = [0.75 + 0.5 * bounded(s.performance) for s in candidates]
    elif strategy == "trend":
        weights_by_store = [0.8 + 0.4 * bounded(s.trend) for s in candidates]
    elif strategy == "marketing":
        candidates_with_campaign = [s for s in candidates if s.marketing > 0]
        if not candidates_with_campaign:
            return Allocation(
                rng.choice(candidates), "uniform", len(candidates), "marketing"
            )
        candidates = candidates_with_campaign
        weights_by_store = [
            1 + 0.5 * min(s.marketing, 30) / (min(s.marketing, 30) + 10)
            for s in candidates
        ]
    else:
        return Allocation(rng.choice(candidates), "uniform", len(candidates))
    return Allocation(
        rng.choices(candidates, weights=weights_by_store)[0], strategy, len(candidates)
    )
