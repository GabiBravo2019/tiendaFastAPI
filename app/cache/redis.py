"""
Redis cache service for caching frequently accessed data.
Improves performance and reduces database load.
"""

import json
from typing import Optional, Any
import redis.asyncio as redis
from app.core.config import get_settings
from app.core.logger import logger


settings = get_settings()


class CacheService:
    """
    Redis cache service using async/await.
    Provides key-value caching with TTL support.
    """
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
    
    async def connect(self):
        """
        Establish Redis connection.
        Called during application startup.
        """
        try:
            self.redis_client = await redis.from_url(
                settings.redis_url,
                encoding="utf8",
                decode_responses=True
            )
            # Test connection
            await self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {str(e)}")
            self.redis_client = None
    
    async def disconnect(self):
        """
        Close Redis connection.
        Called during application shutdown.
        """
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Redis connection closed")
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        if not self.redis_client:
            return None
        
        try:
            data = await self.redis_client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Cache get error for key '{key}': {str(e)}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set value in cache with TTL.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (default 1 hour)
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.redis_client:
            return False
        
        try:
            serialized_value = json.dumps(value)
            await self.redis_client.setex(key, ttl, serialized_value)
            return True
        except Exception as e:
            logger.error(f"Cache set error for key '{key}': {str(e)}")
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            bool: True if key existed and was deleted
        """
        if not self.redis_client:
            return False
        
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Cache delete error for key '{key}': {str(e)}")
            return False
    
    async def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        Useful for invalidating related cache entries.
        
        Args:
            pattern: Redis key pattern (e.g., "roles:*")
            
        Returns:
            int: Number of keys deleted
        """
        if not self.redis_client:
            return 0
        
        try:
            keys = await self.redis_client.keys(pattern)
            if keys:
                return await self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Cache clear pattern error for '{pattern}': {str(e)}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.
        
        Args:
            key: Cache key
            
        Returns:
            bool: True if key exists
        """
        if not self.redis_client:
            return False
        
        try:
            return await self.redis_client.exists(key) > 0
        except Exception as e:
            logger.error(f"Cache exists error for key '{key}': {str(e)}")
            return False
    
    async def flush_all(self):
        """
        Clear all cache entries.
        WARNING: Use with caution in production!
        """
        if not self.redis_client:
            return
        
        try:
            await self.redis_client.flushdb()
            logger.warning("All cache entries cleared")
        except Exception as e:
            logger.error(f"Cache flush error: {str(e)}")


# Global cache service instance
cache_service = CacheService()


async def get_cache_service() -> CacheService:
    """
    Dependency injection for cache service.
    
    Usage:
        @router.get("/items")
        async def get_items(cache: CacheService = Depends(get_cache_service)):
            cached = await cache.get("all_items")
            if cached:
                return cached
    """
    return cache_service
