from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from config import config
from database.users import create_user, update_premium_expiry, check_premium_status, get_total_users_count, get_premium_users_count
from database.logs import log_usage, check_daily_limit, get_usage_today
from database.payments import create_payment_request, update_payment_status
from bot.downloader import downloader
from bot.limits import get_limit_info
from bot.premium import PREMIUM_TEXT, get_admin_approval_keyboard
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Helper to check admin
async def is_admin(_, __, message: Message):
    return message.from_user.id in config.ADMIN_IDS

admin_filter = filters.create(is_admin)

def register_handlers(app: Client):
    
    @app.on_message(filters.command("start"))
    async def start_handler(client: Client, message: Message):
        await create_user(message.from_user.id, message.from_user.first_name)
        await message.reply_text(
            "👋 **Welcome to TeraBox Downloader Bot!**\n\n"
            "Send me a TeraBox link to:\n"
            "⬇️ Download Video\n"
            "▶️ Watch Online\n\n"
            "Check /premium for unlimited access.",
             reply_markup=InlineKeyboardMarkup([
                 [InlineKeyboardButton("⭐ Buy Premium", callback_data="premium_info")],
                 [InlineKeyboardButton("📊 Check Limit", callback_data="check_limit")]
             ])
        )

    @app.on_message(filters.command("premium") | filters.regex("Buy Premium"))
    async def premium_handler(client: Client, message: Message):
        await message.reply_photo(
            photo=config.QR_CODE_PATH,
            caption=PREMIUM_TEXT
        )

    @app.on_callback_query(filters.regex("premium_info"))
    async def premium_cb(client: Client, callback: CallbackQuery):
         await client.send_photo(
            chat_id=callback.message.chat.id,
            photo=config.QR_CODE_PATH,
            caption=PREMIUM_TEXT
        )
         await callback.answer()

    @app.on_callback_query(filters.regex("check_limit"))
    async def check_limit_cb(client: Client, callback: CallbackQuery):
        info = await get_limit_info(callback.from_user.id)
        await callback.message.reply_text(info)
        await callback.answer()

    @app.on_message(filters.photo)
    async def payment_screenshot_handler(client: Client, message: Message):
        # User sends a photo, assume it's a payment screenshot if they just saw premium info?
        # Or just handle all photos as potential payments if generic.
        # Better: check if caption contains something or just assume.
        # User instructions said "Send payment screenshot".
        
        # Forward to admin
        if not config.ADMIN_IDS:
            await message.reply_text("❌ Admin not configured.")
            return

        # Confirm to user
        sent_msg = await message.reply_text("✅ Payment screenshot received. Waiting for admin approval...")
        
        # In Log payment
        await create_payment_request(message.from_user.id, message.id, message.photo.file_id)

        # Notify Admins
        for admin_id in config.ADMIN_IDS:
            try:
                await client.send_photo(
                    chat_id=admin_id,
                    photo=message.photo.file_id,
                    caption=f"💰 **New Payment Received**\nUser: {message.from_user.mention} (`{message.from_user.id}`)\nTime: {datetime.now()}",
                    reply_markup=get_admin_approval_keyboard(message.from_user.id, message.id)
                )
            except Exception as e:
                logger.error(f"Failed to send to admin {admin_id}: {e}")

    # Admin actions
    @app.on_callback_query(filters.regex(r"approve_(\d+)_(\d+)_(\d+)"))
    async def approve_payment_cb(client: Client, callback: CallbackQuery):
        # Data: approve_USERID_MSGID_DAYS
        try:
            _, user_id, msg_id, days = callback.data.split("_")
            user_id, msg_id, days = int(user_id), int(msg_id), int(days)
            
            expiry = datetime.now() + timedelta(days=days)
            await update_premium_expiry(user_id, expiry)
            await update_payment_status(user_id, msg_id, "approved")
            
            # Update Admin msg
            await callback.message.edit_caption(
                caption=f"{callback.message.caption}\n\n✅ **Approved for {days} days** by {callback.from_user.mention}"
            )
            
            # Notify User
            await client.send_message(
                chat_id=user_id,
                text=f"🎉 **Premium Activated!**\n\nValidity: {days} Days.\nEnjoy unlimited downloads and streaming!"
            )
        except Exception as e:
            await callback.answer(f"Error: {e}", show_alert=True)

    @app.on_callback_query(filters.regex(r"reject_(\d+)_(\d+)"))
    async def reject_payment_cb(client: Client, callback: CallbackQuery):
         # Data: reject_USERID_MSGID
        try:
            _, user_id, msg_id = callback.data.split("_")
            user_id, msg_id = int(user_id), int(msg_id)
            
            await update_payment_status(user_id, msg_id, "rejected")
            
             # Update Admin msg
            await callback.message.edit_caption(
                caption=f"{callback.message.caption}\n\n❌ **Rejected** by {callback.from_user.mention}"
            )
            
            # Notify User
            await client.send_message(
                chat_id=user_id,
                text="❌ **Payment Rejected**\nPlease contact admin if this is a mistake."
            )
        except Exception as e:
            await callback.answer(f"Error: {e}", show_alert=True)


    @app.on_message(filters.command("admin") & admin_filter)
    async def admin_panel(client: Client, message: Message):
        total = await get_total_users_count()
        premium = await get_premium_users_count()
        # simplified stats
        await message.reply_text(
            f"👮‍♂️ **Admin Panel**\n\n"
            f"👥 Total Users: {total}\n"
            f"💎 Premium Users: {premium}\n"
        )

    # Link Handler
    @app.on_message(filters.text & ~filters.command(["start", "premium", "admin"]))
    async def link_handler(client: Client, message: Message):
        text = message.text
        if "terabox" not in text and "teraboxapp" not in text:
            # Ignore non-terabox text
            return
            
        # Check permissions
        """
        Flow:
        1. Check limit.
        2. If limit reached, send PROMPT to buy premium.
        3. If allowed, process link.
        """
        
        can_proceed_limit = await check_daily_limit(message.from_user.id)
        if not can_proceed_limit:
            await message.reply_text(
                "❌ **Daily Limit Reached**\n\n"
                "You have used your 3 free daily requests.\n"
                "Buy Premium to continue.",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⭐ Buy Premium", callback_data="premium_info")]])
            )
            return

        msg = await message.reply_text("🔎 Processing link...")
        
        try:
            data = await downloader.get_file_info(text)
            if "error" in data:
                await msg.edit_text(f"❌ Error: {data['error']}")
                return
            
            # Log usage
            # We log ONLY if they download/stream? Or just fetching metadata counts?
            # User request said: "Free users: 3 downloads/streams per day".
            # Metadata fetching *prep* might not count, but presenting the options usually implies intent.
            # Let's count it when they click "Download" or "Stream".
            # But the user logic says "If limit reached -> show message". If we wait for click, we show message on click.
            # But here we just show the card. So counting happens on ACTION.
            
            title = data['title']
            size = data['size']
            thumb = data['thumb']
            dlink = data['dlink']
            fs_id = data['fs_id']
            share_key = data['share_key'] # Need this to reconstruct if needed or pass info
            
            # Create stream link
            # /stream/{fs_id}?shareid={shareid}&uk={uk}... 
            # Dlink usually contains all necessary tokens but expires.
            # We might need to proxy using the dlink directly or reconstruct params.
            # For simplicity, we'll embed the `dlink` or `video_id` in callback state or DB?
            # Storing dlink in callback data might be too long (>64 chars).
            # Better: Store data in temporary cache or assume we can refetch/pass minimal info.
            # Or Base64 encode the relevant parts?
            # If dlink is long, we can't put in callback.
            # Strategy: Simply pass `share_key` and `fs_id` in callback and refetch or cache?
            # User wants: /stream/<video_id>
            # Let's generate a unique ID for this request or usage/hash?
            # For now, let's use fs_id but we need share_key too.
            # We can put `fs_id` in callback and `share_key`?
            
            buttons = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("⬇️ Download", callback_data=f"dl_{fs_id}_{share_key}"),
                    InlineKeyboardButton("▶️ Watch Online", callback_data=f"stream_{fs_id}_{share_key}")
                ]
            ])
            
            # Send result
            if thumb:
                await message.reply_photo(thumb, caption=f"🎬 **{title}**\n📦 Size: {size}", reply_markup=buttons)
            else:
                await message.reply_text(f"🎬 **{title}**\n📦 Size: {size}", reply_markup=buttons)
            
            await msg.delete()

        except Exception as e:
            await msg.edit_text(f"Error: {e}")
            logger.error(f"Link process error: {e}")


    @app.on_callback_query(filters.regex(r"^(dl|stream)_"))
    async def process_media_cb(client: Client, callback: CallbackQuery):
        # Format: action_fsid_sharekey
        parts = callback.data.split("_")
        action = parts[0]
        fs_id = parts[1]
        share_key = "_".join(parts[2:]) # In case share_key has underscores
        
        # Re-check limit before delivering content
        user_id = callback.from_user.id
        if not await check_daily_limit(user_id):
             await callback.answer("❌ Daily limit reached. Buy Premium.", show_alert=True)
             return

        # Refetch link info because DLink expires and we need fresh one for stream/download
        # We need the original full share_key? 
        # Wait, if we truncated share_key, we can't refetch.
        # Alternative: We received the original LINK in the message history? Or we just assume `surl` format.
        # If share_key is `1VIy...`, it fits in callback.
        
        # Ideally we should store this temporary metadata in DB or a cache to avoid re-fetching overhead + callback limits.
        # But for this simple bot, let's assume `share_key` fits.
        
            
        # We need to construct a URL to fetch info again?
        # `TeraBoxDownloader` takes the Full URL usually.
        # Construct URL: 1024terabox.com/s/1{share_key} (add back the '1' prefix)
        url = f"https://1024terabox.com/s/1{share_key}"
        
        try:
            info = await downloader.get_file_info(url)
            if "error" in info:
                await callback.answer("Link expired or error.", show_alert=True)
                return
            
            dlink = info['dlink']
            # Log usage now
            await log_usage(user_id, url, "download" if action == "dl" else "stream")
            
            if action == "dl":
                await callback.message.reply_text(
                    f"⬇️ **Download Link**:\n\n{dlink}\n\n⚠️ Link expires in 8 hours."
                )
            else:
                # Stream Link
                # We need to return a URL that points to OUR server: http://HOST:PORT/stream/{video_id}?dlink=...
                # Passing dlink in query params is risky if it's huge?
                # Better: `enc_dlink` or just pass it. Dlinks are usually long.
                # Maybe POST to our server to create a session?
                # Simplest: Base64 encode dlink and put in URL?
                # Or generate a unique ID mapped to dlink in memory/redis.
                
                # For this task, let's try passing dlink (url encoded) if it fits. 
                # Or just put `fs_id` and generic info, and let the backend fetch it?
                # The backend needs cookies. 
                # If backend has cookies, it can refetch `dlink` from `fs_id` + `share_key`?
                # Yes, if we pass `share_key` + `fs_id` to the stream endpoint, the server can call `get_file_info` logic!
                
                stream_url = f"{config.BASE_URL}/stream/{fs_id}?share_key={share_key}"
                
                await callback.message.reply_text(
                    f"▶️ **Watch Online**:\n\n{stream_url}\n\n⚠️ Open in VLC or Player."
                )
                
            await callback.answer()
            
        except Exception as e:
            try:
                await callback.answer(f"Error: {e}", show_alert=True)
            except Exception:
                pass # Ignore if query is invalid/expired
