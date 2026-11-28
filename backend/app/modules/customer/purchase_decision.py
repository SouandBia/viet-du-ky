from dataclasses import dataclass
from random import Random

from app.modules.customer.allocation import bounded
from app.modules.customer.generator import Customer


@dataclass(frozen=True)
class Offer:
    product: str
    price: int
    stock: int
    capacity_left: int
    wait: int
    quality: int
    trust: float
    service: float
    market_price: int = 18


@dataclass(frozen=True)
class Decision:
    reason: str
    probability: float = 0.0


def decide(npc: Customer, offer: Offer, rng: Random):
    if npc.need != offer.product:
        return Decision("need_mismatch")
    if offer.price > npc.budget:
        return Decision("budget")
    if offer.stock < 1:
        return Decision("stock")
    if offer.capacity_left < 1:
        return Decision("capacity")
    if offer.wait > npc.patience:
        return Decision("wait")
    reference_price = (npc.willingness * 2 + offer.market_price) / 3
    value = bounded(1 - offer.price / (reference_price * 1.5))
    quality = bounded(offer.quality / 100 * npc.quality_focus)
    probability = bounded(
        0.55 * value + 0.25 * quality + 0.12 * offer.trust + 0.08 * offer.service,
        0.02,
        0.95,
    )
    return Decision("purchased" if rng.random() < probability else "value", probability)
