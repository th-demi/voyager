from typing import AsyncGenerator

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.logging import get_logger

logger = get_logger(__name__)

# Global Redis client (initialized in lifespan)
_redis_client: Redis | None = None


async def get_redis() -> AsyncGenerator[Redis, None]:
    """Dependency to get Redis client"""
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    try:
        yield _redis_client
    except Exception:
        # Don't close on normal operation, only on shutdown
        pass


async def close_redis():
    """Close Redis connection on shutdown"""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


class CommonDependencies:
    """Common dependencies that can be injected together"""
    def __init__(
        self,
        db: AsyncSession = Depends(get_db),
        redis: Redis = Depends(get_redis)
    ):
        self.db = db
        self.redis = redis


async def get_cache(redis: Redis = Depends(get_redis)):
    """Get cache utility"""
    from aiocache import Cache
    from aiocache.serializers import JsonSerializer
    
    cache = Cache(
        Cache.REDIS,
        endpoint=redis.connection_pool.connection_kwargs.get("host", "localhost"),
        port=redis.connection_pool.connection_kwargs.get("port", 6379),
        serializer=JsonSerializer()
    )
    return cache