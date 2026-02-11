import json
from typing import Any, Optional

from redis.asyncio import Redis


class CacheService:
    """Redis-based caching service"""
    
    def __init__(self, redis: Redis):
        self.redis = redis
        self.default_ttl = 3600  # 1 hour
    
    def _make_key(self, prefix: str, identifier: str) -> str:
        return f"voyager:{prefix}:{identifier}"
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = None,
        nx: bool = False
    ) -> bool:
        """Set value in cache"""
        serialized = json.dumps(value, default=str)
        if nx:
            # Only set if not exists
            result = await self.redis.setnx(key, serialized)
            if result and ttl:
                await self.redis.expire(key, ttl)
            return bool(result)
        
        await self.redis.setex(key, ttl or self.default_ttl, serialized)
        return True
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        result = await self.redis.delete(key)
        return result > 0
    
    async def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate all keys matching pattern"""
        keys = []
        async for key in self.redis.scan_iter(match=pattern):
            keys.append(key)
        
        if keys:
            return await self.redis.delete(*keys)
        return 0
    
    # Trip-specific caching
    
    async def get_trip(self, trip_id: str) -> Optional[dict]:
        return await self.get(self._make_key("trip", trip_id))
    
    async def set_trip(self, trip_id: str, data: dict, ttl: int = 300) -> bool:
        return await self.set(self._make_key("trip", trip_id), data, ttl)
    
    async def invalidate_trip(self, trip_id: str) -> bool:
        return await self.delete(self._make_key("trip", trip_id))
    
    # MCP response caching
    
    async def get_mcp_response(self, service: str, params: dict) -> Optional[Any]:
        key = self._make_key(f"mcp:{service}", hash(json.dumps(params, sort_keys=True)))
        return await self.get(key)
    
    async def set_mcp_response(
        self,
        service: str,
        params: dict,
        data: Any,
        ttl: int = 600
    ) -> bool:
        key = self._make_key(f"mcp:{service}", hash(json.dumps(params, sort_keys=True)))
        return await self.set(key, data, ttl)
    
    # Rate limiting
    
    async def check_rate_limit(self, key: str, limit: int, window: int) -> bool:
        """Check if request is within rate limit"""
        current = await self.redis.get(key)
        if not current:
            await self.redis.setex(key, window, 1)
            return True
        
        count = int(current)
        if count >= limit:
            return False
        
        await self.redis.incr(key)
        return True