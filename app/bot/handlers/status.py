from aiogram import Router
from aiogram.types import Message

router = Router()


@router.message(commands=["status"])
async def status_command(message: Message) -> None:
    await message.answer("All systems operational. Processing queue healthy.")
