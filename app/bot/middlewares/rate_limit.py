import time
from aiogram import BaseMiddleware
from aiogram.types import Message
from app.redis import redis_client


class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, limit: int = 5, interval: int = 10) -> None:
        self.limit = limit
        self.interval = interval

    async def __call__(self, handler, event: Message, data):
        if not isinstance(event, Message) or not event.from_user:
            return await handler(event, data)
        key = f"rate:{event.from_user.id}"
        count = await redis_client.incr(key)
        if count == 1:
            await redis_client.expire(key, self.interval)
        if count > self.limit:
            await event.answer("Too many requests. Please slow down.")
            return None
        return await handler(event, data)
