from datetime import datetime, timedelta
from database.db import db
from config import config

async def log_usage(user_id: int, link: str, type: str = "download"):
    """
    Log usage (download/stream).
    type: 'download' or 'stream'
    """
    if db.db is None: return
    await db.db.usage_logs.insert_one({
        "user_id": user_id,
        "link": link,
        "type": type,
        "date": datetime.now()
    })

async def check_daily_limit(user_id: int) -> bool:
    """
    Check if user reached daily limit.
    Returns True if allowed, False if limit reached.
    """
    if db.db is None: return True # Fail open if DB issue? Or fail closed? 
    # Let's check if premium
    from database.users import check_premium_status
    if await check_premium_status(user_id):
        return True
        
    # Get start of today
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    count = await db.db.usage_logs.count_documents({
        "user_id": user_id,
        "date": {"$gte": today_start}
    })
    
    return count < config.DAILY_LIMIT

async def get_usage_today() -> int:
    if db.db is None: return 0
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    return await db.db.usage_logs.count_documents({"date": {"$gte": today_start}})
