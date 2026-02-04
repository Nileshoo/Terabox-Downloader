import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from app.core.config import settings
from app.core.logging import configure_logging
from app.bot.handlers import start, help as help_handler, account, upgrade, status, links, favorites, admin
from app.bot.middlewares.rate_limit import RateLimitMiddleware
from app.bot.middlewares.spam import SpamFilterMiddleware


def build_dispatcher() -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.message.middleware(RateLimitMiddleware())
    dispatcher.message.middleware(SpamFilterMiddleware())

    dispatcher.include_router(start.router)
    dispatcher.include_router(help_handler.router)
    dispatcher.include_router(account.router)
    dispatcher.include_router(upgrade.router)
    dispatcher.include_router(status.router)
    dispatcher.include_router(favorites.router)
    dispatcher.include_router(admin.router)
    dispatcher.include_router(links.router)
    return dispatcher


async def main() -> None:
    configure_logging()
    bot = Bot(settings.telegram_bot_token, parse_mode=ParseMode.HTML)
    dispatcher = build_dispatcher()
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
