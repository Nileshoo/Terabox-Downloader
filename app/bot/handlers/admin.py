from aiogram import Router
from aiogram.types import Message
from sqlalchemy import select
from app.core.config import settings
from app.db.models import User
from app.db.session import AsyncSessionLocal

router = Router()


def _is_admin(user_id: int) -> bool:
    return user_id in settings.telegram_admin_ids


@router.message(commands=["broadcast"])
async def broadcast(message: Message) -> None:
    if not _is_admin(message.from_user.id):
        await message.answer("Admin only command.")
        return
    if not message.text or len(message.text.split(maxsplit=1)) < 2:
        await message.answer("Usage: /broadcast <message>")
        return
    content = message.text.split(maxsplit=1)[1]
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User.telegram_id))
        user_ids = [row[0] for row in result.all()]
    sent = 0
    for user_id in user_ids:
        try:
            await message.bot.send_message(user_id, content)
            sent += 1
        except Exception:
            continue
    await message.answer(f"Broadcast sent to {sent} users.")
