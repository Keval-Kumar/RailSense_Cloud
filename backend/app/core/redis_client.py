"""Redis cache client with in-memory fallback when Redis is not running."""
import json
import time
import logging
from typing import Any, Optional
import redis
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class CacheManager:
    def __init__(self):
        self._memory_store: dict[str, tuple[str, float]] = {}
        self.hits = 0
        self.misses = 0
        self.mode = "memory-fallback"
        self._client: Optional[redis.Redis] = None
        try:
            client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=1)
            client.ping()
            self._client = client
            self.mode = "redis"
            logger.info("Connected to Redis cache.")
        except Exception as exc:
            logger.info("Redis unavailable (%s); using in-memory cache fallback.", exc)

    def get(self, key: str) -> Optional[Any]:
        if self._client:
            try:
                val = self._client.get(key)
                if val is not None:
                    self.hits += 1
                    return json.loads(val)
                self.misses += 1
                return None
            except Exception:
                pass
        entry = self._memory_store.get(key)
        if entry:
            payload, expires_at = entry
            if expires_at == 0 or time.time() < expires_at:
                self.hits += 1
                return json.loads(payload)
            del self._memory_store[key]
        self.misses += 1
        return None

    def set(self, key: str, value: Any, ttl_seconds: int = 300) -> None:
        serialized = json.dumps(value, default=str)
        if self._client:
            try:
                self._client.setex(key, ttl_seconds, serialized)
                return
            except Exception:
                pass
        expires_at = time.time() + ttl_seconds if ttl_seconds > 0 else 0
        self._memory_store[key] = (serialized, expires_at)

    def health(self) -> dict[str, Any]:
        return {
            "status": "connected" if self.mode == "redis" else "local-memory-fallback",
            "mode": self.mode,
            "hits": self.hits,
            "misses": self.misses,
        }


cache = CacheManager()
