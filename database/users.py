from datetime import datetime
from database.db import db
from config import config

async def get_user(user_id: int):
    if db.db is None: return None
    return await db.db.users.find_one({"_id": user_id})

async def create_user(user_id: int, first_name: str):
    if db.db is None: return
    user = await get_user(user_id)
    if not user:
        await db.db.users.insert_one({
            "_id": user_id,
            "first_name": first_name,
            "premium_expiry": None, # ISO Date or None
            "created_at": datetime.now()
        })

async def update_premium_expiry(user_id: int, expiry_date: datetime):
    if db.db is None: return
    await db.db.users.update_one(
        {"_id": user_id},
        {"$set": {"premium_expiry": expiry_date}}
    )

async def check_premium_status(user_id: int) -> bool:
    if db.db is None: return False
    user = await get_user(user_id)
    if not user: return False
    
    premium_expiry = user.get("premium_expiry")
    if not premium_expiry:
        return False
        
    if isinstance(premium_expiry, str):
         # If stored as string, parse it. But we should store as datetime
         try:
             premium_expiry = datetime.fromisoformat(premium_expiry)
         except:
             return False

    if premium_expiry > datetime.now():
        return True
    
    return False

async def get_total_users_count() -> int:
    if db.db is None: return 0
    return await db.db.users.count_documents({})

async def get_premium_users_count() -> int:
    if db.db is None: return 0
    return await db.db.users.count_documents({"premium_expiry": {"$gt": datetime.now()}})
