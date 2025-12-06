import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
from pyrogram import Client
from config import config
from database.db import db
from bot.handlers import register_handlers
from server.stream import router as stream_router
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot Client
bot_app = Client(
    "terabox_bot",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN,
    workdir="bot_session"
)

# Register Handlers
register_handlers(bot_app)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up...")
    db.connect()
    
    # Start Bot
    try:
        await bot_app.start()
        me = await bot_app.get_me()
        logger.info(f"Bot started as {me.username}")
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")

    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await bot_app.stop()
    db.close()

app = FastAPI(lifespan=lifespan)
app.include_router(stream_router)

@app.get("/")
async def health():
    return {"status": "running", "service": "TeraBox Downloader"}

if __name__ == "__main__":
    uvicorn.run("server.main:app", host=config.HOST, port=config.PORT, reload=True)
