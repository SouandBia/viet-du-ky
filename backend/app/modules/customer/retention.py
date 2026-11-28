from app.modules.customer.allocation import bounded
from app.modules.customer.purchase_decision import Offer


def satisfaction(offer: Offer) -> int:
    value = bounded(1 - offer.price / (offer.market_price * 3))
    return round(
        100
        * bounded(
            0.55 * offer.quality / 100
            + 0.25 * value
            + 0.2 * offer.service
            - 0.035 * offer.wait
        )
    )


def attendance(previous_satisfaction: int | None) -> float:
    return 0.87 + ((previous_satisfaction or 0) / 100 * 0.11)
