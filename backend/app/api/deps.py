from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_redis
from app.core.security import get_current_active_user, get_optional_user
from app.services.cache_service import CacheService


async def get_cache_service(
    redis: Redis = Depends(get_redis)
) -> AsyncGenerator[CacheService, None]:
    yield CacheService(redis)


class CurrentUser:
    """Dependency to get current authenticated user"""
    def __init__(self, required: bool = True):
        self.required = required
    
    async def __call__(
        self,
        user: Optional[dict] = Depends(get_current_active_user if required else get_optional_user)
    ) -> Optional[dict]:
        if self.required and user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )
        return user


# Convenience instances
RequireAuth = CurrentUser(required=True)
OptionalAuth = CurrentUser(required=False)


class CommonDeps:
    """Bundle common dependencies"""
    def __init__(
        self,
        db: AsyncSession = Depends(get_db),
        redis: Redis = Depends(get_redis),
        cache: CacheService = Depends(get_cache_service),
        user: Optional[dict] = Depends(OptionalAuth)
    ):
        self.db = db
        self.redis = redis
        self.cache = cache
        self.user = user