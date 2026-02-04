from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.api.deps import get_db
from app.db.models import Payment, User
from app.schemas.payment import PaymentInitiate, PaymentStatus
from app.services.payments import initiate_payment, confirm_payment

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/initiate", response_model=PaymentStatus)
async def initiate(payload: PaymentInitiate, session: AsyncSession = Depends(get_db)) -> PaymentStatus:
    result = await session.execute(select(User).limit(1))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    payment = await initiate_payment(user, session, payload.plan, payload.provider)
    return PaymentStatus(status=payment.status, payment_id=payment.id)


@router.post("/confirm/{payment_id}")
async def confirm(payment_id: int, plan: str, session: AsyncSession = Depends(get_db)) -> dict:
    result = await session.execute(select(Payment).where(Payment.id == payment_id))
    payment = result.scalar_one_or_none()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    result = await session.execute(select(User).where(User.id == payment.user_id))
    user = result.scalar_one()
    await confirm_payment(user, session, payment, plan)
    return {"status": "confirmed"}
