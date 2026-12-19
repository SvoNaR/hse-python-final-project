import json
from typing import Any

import redis.asyncio as aioredis

from app.core.config import CACHE_TTL, REDIS_URL

_redis: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(REDIS_URL, decode_responses=True)
    return _redis


async def cached_get(key: str) -> Any | None:
    try:
        r = await get_redis()
        raw = await r.get(key)
    except (OSError, aioredis.RedisError):
        return None
    if raw is None:
        return None
    return json.loads(raw)


async def cached_set(key: str, value: Any) -> None:
    try:
        r = await get_redis()
        await r.set(key, json.dumps(value, ensure_ascii=False), ex=CACHE_TTL)
    except (OSError, aioredis.RedisError):
        # если redis лежит — просто не кешируем
        pass