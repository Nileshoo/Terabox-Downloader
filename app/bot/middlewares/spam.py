from aiogram import BaseMiddleware
from aiogram.types import Message

BLOCKED_WORDS = {"spam", "scam"}


class SpamFilterMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data):
        if isinstance(event, Message) and event.text:
            lowered = event.text.lower()
            if any(word in lowered for word in BLOCKED_WORDS):
                await event.answer("Message blocked due to spam policy.")
                return None
        return await handler(event, data)
