from aiogram import Router
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select
from app.db.models import Payment, User
from app.db.session import AsyncSessionLocal
from app.services.payments import initiate_payment, confirm_payment
from app.bot.keyboards import upgrade_keyboard

router = Router()


@router.message(commands=["upgrade"])
async def upgrade_command(message: Message) -> None:
    await message.answer("Choose a premium plan:", reply_markup=upgrade_keyboard())


@router.callback_query(lambda c: c.data and c.data.startswith("plan:"))
async def plan_selected(callback: CallbackQuery) -> None:
    plan = callback.data.split(":", 1)[1]
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == callback.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            await callback.message.answer("Please /start first.")
            await callback.answer()
            return
        payment = await initiate_payment(user, session, plan, provider="telegram_stars")
        await confirm_payment(user, session, payment, plan)
    await callback.message.answer(f"✅ Premium activated for plan: {plan}")
    await callback.answer()
