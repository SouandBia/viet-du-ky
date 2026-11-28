from collections import Counter
from random import Random

import pytest

from app.modules.customer.allocation import Store, allocate, performance_score
from app.modules.customer.generator import Customer
from app.modules.customer.purchase_decision import Offer, decide

NPC = Customer("1", "hai-ninh", "khoai_gieo", 30, 24, 3, 1)
STORES = [
    Store(str(i), "hai-ninh", "khoai_gieo", i / 4, marketing=30 * i) for i in range(5)
]


def test_uniform_over_many_seeds():
    counts = Counter(
        allocate(NPC, STORES, {"uniform": 1}, Random(seed)).store.id
        for seed in range(8000)
    )
    assert all(1450 < value < 1750 for value in counts.values())
    assert len(counts) == 5


def test_empty_region_conserves_npcs_and_performance_is_capped():
    assert allocate(NPC, [], {"uniform": 40, "revenue": 30}, Random(2)).store is None
    assert 0 < performance_score(0, 0, 0, 0.5, 0) < 1
    assert performance_score(10**9, 4, 4, 1, 1) <= 1


@pytest.mark.parametrize(
    "budget,stock,capacity,wait,product,reason",
    [
        (9, 1, 1, 0, "khoai_gieo", "budget"),
        (30, 0, 1, 0, "khoai_gieo", "stock"),
        (30, 1, 0, 0, "khoai_gieo", "capacity"),
        (30, 1, 1, 4, "khoai_gieo", "wait"),
        (30, 1, 1, 0, "coffee", "need_mismatch"),
    ],
)
def test_rejections(budget, stock, capacity, wait, product, reason):
    npc = Customer("2", NPC.region, NPC.need, budget, 24, 3, 1)
    assert (
        decide(
            npc, Offer(product, 10, stock, capacity, wait, 85, 0.5, 0.8), Random(2)
        ).reason
        == reason
    )


def test_price_effect_and_budget_boundary():
    cheap = Offer("khoai_gieo", 12, 1, 1, 0, 85, 0.5, 0.8)
    high = Offer("khoai_gieo", 30, 1, 1, 0, 85, 0.5, 0.8)
    counts = [
        sum(
            decide(NPC, offer, Random(seed)).reason == "purchased"
            for seed in range(2000)
        )
        for offer in (cheap, high)
    ]
    assert counts[0] > counts[1] > 0
