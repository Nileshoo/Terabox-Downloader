import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
MONGO_URI = os.environ.get("MONGO_URI")
CHANNEL_ID = os.environ.get("CHANNEL_ID") # ID of the channel for force subscribe
ADMIN_ID = os.environ.get("ADMIN_ID") # Your Telegram User ID
DAILY_LIMIT = int(os.environ.get("DAILY_LIMIT", 3))
PREMIUM_PRICE = os.environ.get("PREMIUM_PRICE", "50")
