import redis.asyncio as redis
from fastapi import HTTPException, status

from .config import settings

redis_client = redis.from_url(settings.redis_url, decode_responses=True)


async def rate_limit(user_id: int) -> None:
    """Fixed-window limiter: N requests per minute per user."""
    key = f"rl:{user_id}"
    count = await redis_client.incr(key)
    if count == 1:
        await redis_client.expire(key, 60)
    if count > settings.rate_limit_per_minute:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded")

