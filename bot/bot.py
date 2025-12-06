import os
import logging
import threading
import asyncio
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from config import BOT_TOKEN, CHANNEL_ID, ADMIN_ID, DAILY_LIMIT, PREMIUM_PRICE
from database import db
from terabox import get_terabox_data

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Flask app for keep-alive
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# Helper: Check Force Subscribe
async def check_subscription(user_id, bot):
    if not CHANNEL_ID:
        return True
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ['member', 'creator', 'administrator']:
            return True
    except Exception as e:
        logger.error(f"Error checking subscription: {e}")
        # If channel not found or bot not admin, fail open or closed? 
        # Let's assume fail open for now to avoid blocking if config is wrong
        return True 
    return False

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if db:
        db.add_user(user.id)
    
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=f"Hi {user.first_name}! Send me a Terabox link to watch or download."
    )

async def buy_premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"""
⭐️ **Premium Plan** ⭐️

✅ Unlimited Downloads
✅ No Force Subscribe
✅ No Ads (if any)

Price: ₹{PREMIUM_PRICE} / Month

**Payment Methods:**
UPI ID: `yourupi@bank` (Replace with actual)

After payment, send the screenshot to Admin: @{ADMIN_ID}
    """
    await context.bot.send_message(chat_id=update.effective_chat.id, text=text, parse_mode='Markdown')

async def add_premium_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if str(user_id) != str(ADMIN_ID):
        return

    try:
        target_user_id = int(context.args[0])
        days = int(context.args[1])
        if db:
            db.add_premium(target_user_id, days)
            await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Added premium to {target_user_id} for {days} days.")
            try:
                await context.bot.send_message(chat_id=target_user_id, text=f"🎉 You have been granted Premium for {days} days!")
            except:
                pass
        else:
             await context.bot.send_message(chat_id=update.effective_chat.id, text="Database not connected.")
    except (IndexError, ValueError):
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Usage: /premium <user_id> <days>")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message_text = update.message.text

    if not ("terabox" in message_text or "1024tera" in message_text):
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Please send a valid Terabox link.")
        return

    # 1. Check Force Subscribe
    is_subscribed = await check_subscription(user_id, context.bot)
    if not is_subscribed:
        # Check if premium (Premium users bypass force sub? Plan says "No force subscribe" for premium)
        is_premium = db.check_premium(user_id) if db else False
        if not is_premium:
            keyboard = [[InlineKeyboardButton("Join Channel", url=f"https://t.me/{CHANNEL_ID.replace('@', '')}")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Please join our channel to use this bot.", reply_markup=reply_markup)
            return

    # 2. Check Daily Limit
    if db:
        is_premium = db.check_premium(user_id)
        if not is_premium:
            usage = db.get_daily_usage(user_id)
            if usage >= DAILY_LIMIT:
                await context.bot.send_message(chat_id=update.effective_chat.id, text="❌ Daily limit reached. /buy premium for unlimited access.")
                return

    status_msg = await context.bot.send_message(chat_id=update.effective_chat.id, text="🔄 Processing...")

    # 3. Process Link
    try:
        data = get_terabox_data(message_text)
        
        if not data:
             await context.bot.edit_message_text(chat_id=update.effective_chat.id, message_id=status_msg.message_id, text="❌ Failed to extract link. Please try again.")
             return

        # Parse data (Adjust based on actual API response)
        # Assuming data is a dict with keys or we dump it for now if unsure
        # Let's try to find keys:
        stream_url = data.get('stream_url') or data.get('url') or data.get('link')
        download_url = data.get('download_url') or data.get('direct_link') or data.get('link')
        
        if not stream_url and not download_url:
             # Fallback if structure is different
             await context.bot.edit_message_text(chat_id=update.effective_chat.id, message_id=status_msg.message_id, text=f"❌ Could not find links in response.\nDebug: {str(data)[:100]}")
             return

        keyboard = []
        if stream_url:
            keyboard.append([InlineKeyboardButton("🎬 Watch Online", url=stream_url)])
        if download_url:
            keyboard.append([InlineKeyboardButton("📥 Download", url=download_url)])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await context.bot.edit_message_text(
            chat_id=update.effective_chat.id, 
            message_id=status_msg.message_id, 
            text="✅ Link Extracted!", 
            reply_markup=reply_markup
        )

        # 4. Update Usage
        if db and not is_premium:
            db.update_usage(user_id)

    except Exception as e:
        logger.error(f"Error processing link: {e}")
        await context.bot.edit_message_text(chat_id=update.effective_chat.id, message_id=status_msg.message_id, text="❌ An error occurred.")

if __name__ == '__main__':
    # Start Flask
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()

    if not BOT_TOKEN:
        print("Error: TELEGRAM_BOT_TOKEN not found.")
    else:
        application = ApplicationBuilder().token(BOT_TOKEN).build()
        
        application.add_handler(CommandHandler('start', start))
        application.add_handler(CommandHandler('buy', buy_premium))
        application.add_handler(CommandHandler('premium', add_premium_command))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
        
        application.run_polling()
