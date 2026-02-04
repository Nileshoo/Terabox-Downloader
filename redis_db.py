import logging
from upstash_redis import AsyncRedis
from config import REDIS_URL, REDIS_TOKEN

log = logging.getLogger("telethon")

db = AsyncRedis(url=REDIS_URL, token=REDIS_TOKEN)
_cache = {}


async def get_key(key):
    if key in _cache:
        return _cache[key]

    value = await db.get(key)
    if value is not None:
        _cache[key] = value
    return value


async def set_key(key, value, ex=None):
    _cache[key] = value
    if ex:
        return await db.set(key, value, ex=ex)
    return await db.set(key, value)


async def del_key(key):
    if key in _cache:
        del _cache[key]
    return await db.delete(key)


log.info("✅ Upstash Redis connected successfully.")
