import logging
import os

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from bot import router
from config import BOT_TOKEN, PORT, WEBHOOK_PATH, WEBHOOK_SECRET, WEBHOOK_URL


logging.basicConfig(level=logging.INFO, format="%(name)s - %(levelname)s - %(message)s")
log = logging.getLogger("main")


def _build_webhook_url():
    base = WEBHOOK_URL.rstrip("/")
    path = WEBHOOK_PATH if WEBHOOK_PATH.startswith("/") else f"/{WEBHOOK_PATH}"
    return f"{base}{path}"


async def on_startup(bot: Bot):
    webhook_url = _build_webhook_url()
    secret = WEBHOOK_SECRET or None
    await bot.set_webhook(webhook_url, secret_token=secret)
    log.info("Webhook set to %s", webhook_url)


async def on_shutdown(bot: Bot):
    await bot.delete_webhook(drop_pending_updates=False)
    log.info("Webhook removed")


async def healthz(_request: web.Request):
    return web.Response(text="ok")


def main():
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode="Markdown"))
    dp = Dispatcher()
    dp.include_router(router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()
    app.router.add_get("/healthz", healthz)

    secret = WEBHOOK_SECRET or None
    SimpleRequestHandler(dp, bot, secret_token=secret).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    web.run_app(app, host="0.0.0.0", port=PORT)


if __name__ == "__main__":
    main()
