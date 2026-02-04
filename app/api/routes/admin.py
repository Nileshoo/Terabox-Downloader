from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_db, admin_auth
from app.db.models import User, Payment, UsageLog

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(admin_auth)])


@router.get("/users")
async def list_users(session: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await session.execute(select(User))
    return [
        {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "username": user.username,
            "tier": user.tier,
            "daily_count": user.daily_count,
            "premium_expiry": user.premium_expiry,
            "is_banned": user.is_banned,
        }
        for user in result.scalars().all()
    ]


@router.get("/payments")
async def list_payments(session: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await session.execute(select(Payment))
    return [
        {
            "id": payment.id,
            "user_id": payment.user_id,
            "provider": payment.provider,
            "amount": payment.amount,
            "status": payment.status,
            "created_at": payment.created_at,
        }
        for payment in result.scalars().all()
    ]


@router.get("/usage")
async def usage_logs(session: AsyncSession = Depends(get_db)) -> list[dict]:
    result = await session.execute(select(UsageLog).limit(100))
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "video_url": log.video_url,
            "action": log.action,
            "timestamp": log.timestamp,
        }
        for log in result.scalars().all()
    ]


@router.post("/ban/{user_id}")
async def ban_user(user_id: int, session: AsyncSession = Depends(get_db)) -> dict:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    user.is_banned = True
    await session.commit()
    return {"status": "banned"}


@router.post("/unban/{user_id}")
async def unban_user(user_id: int, session: AsyncSession = Depends(get_db)) -> dict:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    user.is_banned = False
    await session.commit()
    return {"status": "unbanned"}


@router.post("/limits/{user_id}")
async def set_daily_limit(user_id: int, limit: int, session: AsyncSession = Depends(get_db)) -> dict:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    user.custom_daily_limit = limit
    await session.commit()
    return {"status": "updated", "daily_limit": limit}
