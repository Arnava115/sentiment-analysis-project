import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

class CacheManager:
    """No-op cache manager (caching disabled)"""
    def __init__(self, redis_url: Optional[str] = None):
        logger.info("CacheManager initialized (no caching)")

    async def get(self, key: str) -> Optional[Any]:
        return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        return False

    async def delete(self, key: str) -> bool:
        return False

    async def exists(self, key: str) -> bool:
        return False

    async def expire(self, key: str, ttl: int) -> bool:
        return False

    async def clear_pattern(self, pattern: str) -> int:
        return 0

    async def health_check(self) -> bool:
        return False

    async def close(self):
        logger.info("CacheManager closed (no caching)") 