import os
import json
import time
import asyncio
import logging
from typing import Optional, Dict, Any
import aiosqlite
from ..config import settings

logger = logging.getLogger(__name__)

class CacheManager:
    def __init__(self):
        self.db_path = settings.DB_PATH
        self._lock = asyncio.Lock()
        self._initialized = False
        self._connection: Optional[aiosqlite.Connection] = None

    async def init_db(self):
        if self._initialized:
            return
        async with self._lock:
            if self._initialized:
                return
            os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
            self._connection = await aiosqlite.connect(self.db_path)
            await self._connection.execute("""
                CREATE TABLE IF NOT EXISTS analysis_cache (
                    key TEXT PRIMARY KEY,
                    data TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    ttl REAL NOT NULL
                )
            """)
            await self._connection.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON analysis_cache(created_at)")
            await self._connection.execute("DELETE FROM analysis_cache WHERE created_at + ttl < ?", (time.time(),))
            await self._connection.commit()
            self._initialized = True

    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        await self.init_db()
        async with self._lock:
            async with self._connection.execute(
                "SELECT data, created_at, ttl FROM analysis_cache WHERE key=?", (key,)
            ) as cursor:
                row = await cursor.fetchone()
            if row:
                data_str, created_at, ttl = row
                if time.time() - created_at < ttl:
                    return json.loads(data_str)
                await self._connection.execute("DELETE FROM analysis_cache WHERE key=?", (key,))
                await self._connection.commit()
            return None

    async def set(self, key: str, data: Dict[str, Any], ttl: Optional[float] = None) -> bool:
        await self.init_db()
        ttl = ttl or settings.CACHE_TTL_SECONDS
        async with self._lock:
            await self._connection.execute("""
                INSERT OR REPLACE INTO analysis_cache (key, data, created_at, ttl)
                VALUES (?, ?, ?, ?)
            """, (key, json.dumps(data), time.time(), ttl))
            await self._connection.commit()
            return True
        return False

    async def clear_expired(self) -> int:
        await self.init_db()
        async with self._lock:
            await self._connection.execute(
                "DELETE FROM analysis_cache WHERE created_at + ttl < ?", (time.time(),)
            )
            count = self._connection.total_changes
            await self._connection.commit()
            return count

    async def close(self):
        if self._connection:
            await self._connection.close()
            self._connection = None
            self._initialized = False