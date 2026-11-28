from dataclasses import dataclass
from hashlib import sha256
from random import Random


@dataclass(frozen=True)
class Customer:
    id: str
    region: str
    need: str
    budget: int
    willingness: int
    patience: int
    quality_focus: float


def stable_seed(*parts: str | int) -> int:
    return int.from_bytes(
        sha256("|".join(map(str, parts)).encode()).digest()[:8], "big"
    ) % (2**63)


def generate(region: str, count: int, rng: Random):
    identities = rng.sample(range(60), count)
    for index in identities:
        npc_id = f"{region}:{index}"
        profile = Random(stable_seed(npc_id))
        yield Customer(
            npc_id,
            region,
            "khoai_gieo",
            profile.randint(12, 40),
            profile.randint(13, 24),
            profile.randint(1, 6),
            profile.uniform(0.65, 1.35),
        )
