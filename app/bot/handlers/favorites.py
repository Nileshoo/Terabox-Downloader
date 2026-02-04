from aiogram import Router
from aiogram.types import Message
from sqlalchemy import select
from app.db.models import Favorite, User
from app.db.session import AsyncSessionLocal
from app.redis import redis_client

router = Router()


def _last_link_key(telegram_id: int) -> str:
    return f"last_link:{telegram_id}"


@router.message(commands=["favorite"])
async def add_favorite(message: Message) -> None:
    url = await redis_client.get(_last_link_key(message.from_user.id))
    if not url:
        await message.answer("No recent link found. Send a Terabox link first.")
        return
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            await message.answer("Please /start first.")
            return
        session.add(Favorite(user_id=user.id, video_url=url))
        await session.commit()
    await message.answer("Saved to favorites.")


@router.message(commands=["favorites"])
async def list_favorites(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == message.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            await message.answer("Please /start first.")
            return
        result = await session.execute(select(Favorite).where(Favorite.user_id == user.id).limit(10))
        favorites = result.scalars().all()
    if not favorites:
        await message.answer("No favorites yet.")
        return
    lines = "\n".join([f"- {fav.video_url}" for fav in favorites])
    await message.answer(f"Favorites:\n{lines}")
