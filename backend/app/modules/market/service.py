import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from math import isfinite
from random import Random
from typing import Protocol
from zoneinfo import ZoneInfo

from app.core.config import settings
from app.database.session import one, query
from app.modules.customer.allocation import bounded
from app.modules.customer.generator import stable_seed

GAME_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
TTL_SECONDS = 6 * 3600


@dataclass(frozen=True)
class Signal:
    source: str
    observed_at: int
    weather: str
    trend: float
    season: float


class Feed(Protocol):
    def read(self, location: str, slot: int) -> Signal: ...


class FixtureFeed:
    def read(self, location: str, slot: int) -> Signal:
        day = datetime.fromtimestamp(slot, timezone.utc).astimezone(GAME_TZ)
        rng = Random(stable_seed(location, day.toordinal(), "weather-v1"))
        weather = rng.choice(("sun", "sun", "rain"))
        return Signal(
            "fixture-v1",
            slot,
            weather,
            rng.uniform(-0.1, 0.1),
            0.1 if day.month in (1, 2) else 0,
        )


def resolve_signal(feed: Feed, location: str, slot: int) -> Signal:
    try:
        signal = feed.read(location, slot)
        if (
            0 <= slot - signal.observed_at <= TTL_SECONDS
            and signal.weather in ("sun", "rain")
            and (isfinite(signal.trend) and isfinite(signal.season) and signal.source)
        ):
            return Signal(
                signal.source,
                signal.observed_at,
                signal.weather,
                bounded(signal.trend, -0.15, 0.15),
                bounded(signal.season, -0.15, 0.15),
            )
    except (TypeError, ValueError, OSError):
        pass
    fallback = FixtureFeed().read(location, slot)
    return Signal(
        "fixture-fallback-v1",
        fallback.observed_at,
        fallback.weather,
        fallback.trend,
        fallback.season,
    )


def prices(signal: Signal, stock: int, store_count: int):
    demand = bounded(
        1
        + signal.trend
        + signal.season
        + (-0.10 if signal.weather == "rain" else 0.05),
        0.75,
        1.25,
    )
    supply = bounded(stock / max(1, store_count * 4), 0, 2)
    return (
        int(bounded(round(3 + (demand - 1) * 5 - (supply - 1)), 2, 5)),
        int(bounded(round(18 * demand + (1 - supply) * 2), 14, 24)),
        demand,
    )


async def update_market(db, location: str, slot: int, store_count: int):
    total = await one(
        db,
        """
        SELECT COALESCE(sum(i.quantity),0) AS stock
        FROM inventory_lots i JOIN shops s ON s.player_id=i.player_id JOIN properties p ON p.id=s.property_id
        WHERE p.location_id=:region AND i.kind='khoai_gieo' AND s.is_open
    """,
        region=location,
    )
    signal = resolve_signal(FixtureFeed(), location, slot)
    raw, reference, demand = prices(signal, total.stock, store_count)
    await query(
        db,
        """
        INSERT INTO market_snapshots VALUES (:slot,:region,:raw,:reference,:demand,CAST(:signal AS jsonb))
    """,
        slot=slot,
        region=location,
        raw=raw,
        reference=reference,
        demand=demand,
        signal=json.dumps(asdict(signal)),
    )
    return reference, demand


async def current(db, location: str):
    if not settings().market_enabled:
        return None
    return await one(
        db,
        """
        SELECT slot,raw_price,reference_price,demand,signal FROM market_snapshots
        WHERE location_id=:region AND slot >= extract(epoch FROM now()) - :ttl
        ORDER BY slot DESC LIMIT 1
    """,
        region=location,
        ttl=TTL_SECONDS,
    )
