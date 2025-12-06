import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    API_ID = int(os.getenv("API_ID", "0"))
    API_HASH = os.getenv("API_HASH", "")
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    
    MONGO_URI = os.getenv("MONGO_URI", "")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "terabox_bot")
    
    ADMIN_IDS = [int(id) for id in os.getenv("ADMIN_IDS", "").split(",") if id.strip()]
    
    TERABOX_COOKIE_NDUS = os.getenv("TERABOX_COOKIE_NDUS", "")
    TERABOX_COOKIE_LANG = os.getenv("TERABOX_COOKIE_LANG", "en")
    
    # Daily limit for free users
    DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "3"))
    
    # Server config
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8000"))
    BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

    # Payment QR Code
    QR_CODE_PATH = os.getenv("QR_CODE_PATH", "assets/qr.png")
    
    # RapidAPI Configuration
    RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
    RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST", "terabox-downloader-direct-download-link-generator2.p.rapidapi.com")

config = Config()
