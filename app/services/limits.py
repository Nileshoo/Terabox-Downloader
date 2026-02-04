from datetime import timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings
from app.db.models import User
from app.redis import redis_client
from app.utils.time import utc_midnight, utc_now


def _redis_key(telegram_id: int) -> str:
    return f"daily_count:{telegram_id}"


async def get_or_create_user(session: AsyncSession, telegram_id: int, username: str | None) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if user:
        if username and user.username != username:
            user.username = username
            await session.commit()
        return user

    user = User(telegram_id=telegram_id, username=username)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def ensure_daily_reset(user: User, session: AsyncSession) -> None:
    now = utc_now()
    if not user.last_reset or user.last_reset < utc_midnight(now):
        user.daily_count = 0
        user.last_reset = now
        await session.commit()
        await redis_client.delete(_redis_key(user.telegram_id))


async def get_daily_count(user: User) -> int:
    key = _redis_key(user.telegram_id)
    cached = await redis_client.get(key)
    if cached is not None:
        return int(cached)
    return user.daily_count


async def increment_daily_count(user: User, session: AsyncSession) -> int:
    key = _redis_key(user.telegram_id)
    count = await redis_client.incr(key)
    ttl_seconds = int((utc_midnight(utc_now()) + timedelta(days=1) - utc_now()).total_seconds())
    await redis_client.expire(key, ttl_seconds)
    user.daily_count = count
    user.last_reset = utc_now()
    await session.commit()
    return count


async def can_process_request(user: User, session: AsyncSession) -> bool:
    await ensure_daily_reset(user, session)
    count = await get_daily_count(user)
    if user.custom_daily_limit is not None:
        return count < user.custom_daily_limit
    if user.tier == "premium":
        return True
    return count < settings.free_daily_limit
