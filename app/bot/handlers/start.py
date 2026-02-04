from aiogram import Router
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import AsyncSessionLocal
from app.services.limits import get_or_create_user

router = Router()

DISCLAIMER = (
    "Disclaimer: This bot processes only publicly accessible Terabox links. "
    "Do not use it for DRM-protected or private content."
)


@router.message(commands=["start"])
async def start_command(message: Message) -> None:
    async with AsyncSessionLocal() as session:
        await get_or_create_user(session, message.from_user.id, message.from_user.username)
    await message.answer(
        "Welcome to Terabox Stream Bot!\n"
        "Send me a Terabox link and choose whether to stream or download.\n\n"
        f"{DISCLAIMER}"
    )
