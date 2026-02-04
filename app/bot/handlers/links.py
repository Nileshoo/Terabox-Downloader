import asyncio
from aiogram import Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy import select
from app.bot.keyboards import action_keyboard
from app.core.config import settings
from app.db.models import UsageLog, User
from app.db.session import AsyncSessionLocal
from app.redis import redis_client
from app.services.backend_api import fetch_metadata, fetch_stream, fetch_download
from app.services.limits import can_process_request, get_or_create_user, increment_daily_count
from app.utils.validators import is_valid_terabox_url

router = Router()


def _last_link_key(telegram_id: int) -> str:
    return f"last_link:{telegram_id}"


@router.message()
async def handle_link(message: Message) -> None:
    if not message.text or not is_valid_terabox_url(message.text):
        return
    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(session, message.from_user.id, message.from_user.username)
        if user.is_banned:
            await message.answer("Your account is banned. Contact support.")
            return
        if not await can_process_request(user, session):
            await message.answer("Daily limit reached. Upgrade to premium for more.")
            return
    if user.tier == "free":
        await asyncio.sleep(1.5)
    try:
        metadata = await fetch_metadata(message.text)
    except Exception:
        await message.answer("Failed to process that link. Please try again later.")
        return
    if user.tier == "free" and metadata.size_mb > settings.free_max_file_mb:
        await message.answer(
            f"File too large for free tier (limit {settings.free_max_file_mb}MB). Upgrade for larger files."
        )
        return
    await redis_client.set(_last_link_key(message.from_user.id), message.text, ex=3600)
    caption = (
        f"{metadata.title}\n"
        f"Size: {metadata.size_mb}MB\n"
        f"Duration: {metadata.duration_seconds}s\n"
        f"Qualities: {', '.join(metadata.qualities)}"
    )
    if metadata.thumbnail_url:
        await message.answer_photo(metadata.thumbnail_url, caption=caption, reply_markup=action_keyboard())
    else:
        await message.answer(caption, reply_markup=action_keyboard())


@router.callback_query(lambda c: c.data and c.data.startswith("action:"))
async def action_selected(callback: CallbackQuery) -> None:
    action = callback.data.split(":", 1)[1]
    url = await redis_client.get(_last_link_key(callback.from_user.id))
    if not url:
        await callback.message.answer("No recent link found. Send a Terabox link first.")
        await callback.answer()
        return
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == callback.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            await callback.message.answer("Please /start first.")
            await callback.answer()
            return
        if user.is_banned:
            await callback.message.answer("Your account is banned. Contact support.")
            await callback.answer()
            return
        if not await can_process_request(user, session):
            await callback.message.answer("Daily limit reached. Upgrade to premium for more.")
            await callback.answer()
            return
        try:
            if action == "stream":
                payload = await fetch_stream(url)
                await callback.message.answer(
                    f"🎥 Stream link: {payload['stream_url']}\nQuality: {payload['quality']}"
                )
            else:
                payload = await fetch_download(url)
                await callback.message.answer(f"⬇️ Download link: {payload['download_url']}")
        except Exception:
            await callback.message.answer("Failed to process request. Please try again.")
            await callback.answer()
            return
        await increment_daily_count(user, session)
        session.add(UsageLog(user_id=user.id, video_url=url, action=action))
        await session.commit()
    if user.tier == "free":
        await callback.message.answer("Upgrade to premium for faster processing and no ads.")
    await callback.answer()
