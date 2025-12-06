from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import config

# Plans
PLANS = {
    "weekly": {"name": "Weekly", "price": "29", "duration": 7},
    "monthly": {"name": "Monthly", "price": "59", "duration": 30},
    "lifetime": {"name": "Lifetime", "price": "499", "duration": 36500},
}

PREMIUM_TEXT = """
⭐ **PREMIUM PLANS**

1️⃣ **Weekly**: ₹29 / 7 days
2️⃣ **Monthly**: ₹59 / 30 days
3️⃣ **Lifetime**: ₹499 / Forever

✅ **Benefits**:
- Unlimited Downloads
- Watch Online without Ads
- High Speed Streaming
- 24/7 Support

👇 **How to Buy**:
1. Scan the QR Code below.
2. Pay the amount for your desired plan.
3. Send the **Screenshot** of payment here.
"""

def get_premium_plans_markup():
    # Only informational buttons or maybe just text
    # User sends screenshot manually
    pass

def get_admin_approval_keyboard(user_id: int, message_id: int):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Approve (7 Days)", callback_data=f"approve_{user_id}_{message_id}_7"),
            InlineKeyboardButton("Approve (30 Days)", callback_data=f"approve_{user_id}_{message_id}_30")
        ],
        [
             InlineKeyboardButton("Approve (Lifetime)", callback_data=f"approve_{user_id}_{message_id}_36500")
        ],
        [
            InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user_id}_{message_id}")
        ]
    ])
