from random import Random

import pytest
from pydantic import ValidationError

from app.core.treasure_policy import TreasurePolicy
from app.modules.treasure.distribution import Strategy, rewards


def test_random_exhausts_budget_in_bounds_over_many_seeds():
    policy = TreasurePolicy()
    seen_zero = False
    for seed in range(250):
        values = rewards(Strategy.RANDOM_DISTRIBUTION, policy, Random(seed))
        assert len(values) == policy.max_claims
        assert sum(values) == policy.total_coins
        assert all(
            policy.random_min_reward <= amount <= policy.random_max_reward
            for amount in values
        )
        seen_zero |= 0 in values
    assert seen_zero


@pytest.mark.parametrize(
    ("total", "expected"),
    [(1000, [50] * 20), (103, [5] * 17 + [6] * 3), (20, [1] * 20)],
)
def test_equal_has_exact_budget_and_positive_rewards(total, expected):
    policy = TreasurePolicy(total_coins=total)
    values = rewards(Strategy.EQUAL_DISTRIBUTION, policy, Random(5))
    assert sorted(values) == expected
    assert sum(values) == total


@pytest.mark.parametrize(
    "invalid",
    [
        {"max_claims": 0},
        {"total_coins": 10},
        {"random_max_reward": 30},
        {"random_min_reward": 75},
        {"global_daily_coins": 100},
    ],
)
def test_rejects_infeasible_policy(invalid):
    with pytest.raises(ValidationError):
        TreasurePolicy(**invalid)
