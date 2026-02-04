from aiogram import Router
from aiogram.types import Message

router = Router()


@router.message(commands=["help"])
async def help_command(message: Message) -> None:
    await message.answer(
        "Commands:\n"
        "/start - Start the bot\n"
        "/help - Show help\n"
        "/account - Usage stats\n"
        "/upgrade - Premium plans\n"
        "/status - Service status\n"
        "/favorites - Show favorite links\n"
        "/favorite - Save last link to favorites\n"
    )
