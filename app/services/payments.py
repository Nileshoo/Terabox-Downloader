from datetime import timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Payment, User
from app.utils.time import utc_now

PLANS = {
    "daily": timedelta(days=1),
    "weekly": timedelta(weeks=1),
    "monthly": timedelta(days=30),
    "lifetime": None,
}


async def initiate_payment(user: User, session: AsyncSession, plan: str, provider: str) -> Payment:
    if plan not in PLANS:
        raise ValueError("Unsupported plan")
    payment = Payment(user_id=user.id, provider=provider, amount=0, status="pending")
    session.add(payment)
    await session.commit()
    await session.refresh(payment)
    return payment


async def confirm_payment(user: User, session: AsyncSession, payment: Payment, plan: str) -> None:
    payment.status = "confirmed"
    duration = PLANS[plan]
    if duration is None:
        user.tier = "premium"
        user.premium_expiry = None
    else:
        user.tier = "premium"
        user.premium_expiry = utc_now() + duration
    await session.commit()
