from typing import Optional
import redis.asyncio as redis
from app.core.config import settings

_redis: Optional[redis.Redis] = None

async def init_redis():
    global _redis
    if _redis is None:
        _redis = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)

async def shutdown_redis():
    global _redis
    if _redis is not None:
        await _redis.close()
        _redis = None

async def get_redis() -> redis.Redis:
    if _redis is None:
        await init_redis()
    return _redis

def tenant_cache_key(domain: str) -> str:
    return f"tenant:{domain}"
