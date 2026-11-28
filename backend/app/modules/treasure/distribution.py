from enum import Enum
from random import Random, SystemRandom

from app.core.treasure_policy import TreasurePolicy


class Strategy(str, Enum):
    RANDOM_DISTRIBUTION = "RANDOM_DISTRIBUTION"
    EQUAL_DISTRIBUTION = "EQUAL_DISTRIBUTION"


def equal(policy: TreasurePolicy, rng: Random) -> list[int]:
    base, remainder = divmod(policy.total_coins, policy.max_claims)
    return [base + 1] * remainder + [base] * (policy.max_claims - remainder)


def random_amounts(policy: TreasurePolicy, rng: Random) -> list[int]:
    remaining = policy.total_coins
    opening_rewards = []
    for slots_left in reversed(range(policy.max_claims)):
        low = max(
            policy.random_min_reward, remaining - slots_left * policy.random_max_reward
        )
        high = min(
            policy.random_max_reward, remaining - slots_left * policy.random_min_reward
        )
        reward = rng.randint(low, high)
        opening_rewards.append(reward)
        remaining -= reward
    return opening_rewards


STRATEGIES = {
    Strategy.RANDOM_DISTRIBUTION: random_amounts,
    Strategy.EQUAL_DISTRIBUTION: equal,
}


def rewards(
    strategy: Strategy, policy: TreasurePolicy, rng: Random | None = None
) -> list[int]:
    source = rng if rng is not None else SystemRandom()
    amounts = STRATEGIES[strategy](policy, source)
    source.shuffle(amounts)
    return amounts
