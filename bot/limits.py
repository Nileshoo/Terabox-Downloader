from database.logs import check_daily_limit, log_usage, get_usage_today
from database.users import check_premium_status
from config import config

async def check_user_limit(user_id: int) -> bool:
    """
    Returns True if user can proceed (premium or under limit).
    """
    return await check_daily_limit(user_id)

async def get_limit_info(user_id: int) -> str:
    """
    Returns text describing limit status.
    """
    is_premium = await check_premium_status(user_id)
    if is_premium:
        return "✅ **Status**: Premium (Unlimited)"
    
    usage = await get_usage_today()
    limit = config.DAILY_LIMIT
    remaining = max(0, limit - usage)
    
    return f"⚠️ **Free Plan**: {usage}/{limit} used today.\nRemaining: {remaining}"
