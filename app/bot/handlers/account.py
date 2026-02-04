from aiogram import Router
from aiogram.types import Message
from sqlalchemy import select
from app.core.config import settings
from app.db.models import UsageLog, User
from app.db.session import AsyncSessionLocal
from app.services.limits import get_or_create_user, ensure_daily_reset

router = Router()


@router.message(commands=["account"])
async def account_command(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username)
        await ensure_daily_reset(user, session)
        result = await session.execute(
            select(UsageLog).where(UsageLog.user_id == user.id).order_by(UsageLog.timestamp.desc()).limit(5)
        )
        logs = result.scalars().all()
    if user.custom_daily_limit is not None:
        daily_limit = user.custom_daily_limit
    else:
        daily_limit = settings.premium_daily_limit if user.tier == "premium" else settings.free_daily_limit
    history_lines = "\n".join([f"- {log.action}: {log.video_url}" for log in logs]) or "No history yet."
    await message.answer(
        f"Account:\nTier: {user.tier}\nDaily usage: {user.daily_count}/{daily_limit}\n"
        f"Premium expiry: {user.premium_expiry or 'N/A'}\n\nRecent activity:\n{history_lines}"
    )
