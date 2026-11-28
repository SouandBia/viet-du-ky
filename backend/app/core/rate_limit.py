from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.errors import reject


async def limit_minute(key: str, limit: int, unavailable: str):
    try:
        async with (
            Redis.from_url(
                settings().redis_url.get_secret_value(), socket_timeout=2
            ) as redis,
            redis.pipeline(transaction=True) as pipeline,
        ):
            pipeline.incr(key)
            pipeline.expire(key, 60, nx=True)
            count, _ = await pipeline.execute()
    except (OSError, RedisError):
        raise reject(unavailable, 503) from None
    if count > limit:
        raise reject("rate_limited", 429)
