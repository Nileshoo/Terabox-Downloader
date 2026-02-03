import logging
from telethon import TelegramClient
from config import API_ID, API_HASH, BOT_TOKEN
from bot import register_handlers

logging.basicConfig(level=logging.INFO, format="%(name)s - %(levelname)s - %(message)s")
log = logging.getLogger("main")

bot = TelegramClient("bot_session", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

register_handlers(bot)

log.info("✅ Terabox Downloader Bot Started!")

if __name__ == "__main__":
    bot.run_until_disconnected()
