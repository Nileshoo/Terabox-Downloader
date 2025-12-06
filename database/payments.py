from datetime import datetime
from database.db import db
from typing import Optional

async def create_payment_request(user_id: int, screenshot_message_id: int, screenshot_file_id: str):
    if db.db is None: return
    # Check if pending exists?
    # For now just insert new
    await db.db.payments.insert_one({
        "user_id": user_id,
        "screenshot_message_id": screenshot_message_id,
        "screenshot_file_id": screenshot_file_id,
        "status": "pending",
        "created_at": datetime.now()
    })

async def update_payment_status(user_id: int, screenshot_message_id: int, status: str):
    if db.db is None: return
    await db.db.payments.update_one(
        {"user_id": user_id, "screenshot_message_id": screenshot_message_id},
        {"$set": {"status": status}}
    )

async def get_pending_payments():
    if db.db is None: return []
    # Return cursor or list
    cursor = db.db.payments.find({"status": "pending"})
    return await cursor.to_list(length=100)
