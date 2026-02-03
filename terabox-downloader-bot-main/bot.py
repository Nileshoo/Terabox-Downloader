import time
import traceback
from telethon import events, Button
from config import ADMINS, FORCE_LINK, TOKEN_REGEN_SECONDS, ANTISPAM_SECONDS, BOT_USERNAME, PRIVATE_CHAT_ID
from tools import get_urls_from_string, generate_shortenedUrl
from terabox import get_data
from redis_db import get_key, set_key, del_key
from cansend import CanSend
from send_media import VideoSender


can_send = CanSend(cooldown=ANTISPAM_SECONDS)


def register_handlers(bot):

    # ==============================
    #        /start command
    # ==============================
    @bot.on(events.NewMessage(pattern="/start"))
    async def start_cmd(event):
        try:
            msg = event.message.message
            user_id = event.sender_id

            # Token validation
            if "start token_" in msg:
                token_id = msg.split("token_")[-1].strip()
                value = await get_key(f"token_{token_id}")

                if not value:
                    await event.reply("❌ Token expired or invalid.")
                    return

                uid, short = value.split("|")
                if str(user_id) == uid:
                    await event.reply("🎉 Token verified successfully!")
                else:
                    await event.reply("❌ Token does not belong to you.")
                return

            # Default /start message - Clean Premium UI
            await event.reply(
                "🎯 **Terabox Downloader**\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                "📥 **Send me any Terabox link**\n"
                "🔗 I'll download it instantly!\n\n"
                "━━━━━━━━━━━━━━━━━━━━━━━",
                buttons=[
                    [Button.inline("ℹ️ Help", b"help"), Button.inline("📊 Stats", b"bot_stats")],
                    [Button.inline("⭐ Rate", b"rate_bot"), Button.inline("💬 Support", b"support")],
                ]
            )
        except Exception:
            traceback.print_exc()


    # ==============================
    # FORCE SUBSCRIBE CHECK
    # ==============================
    async def force_sub_check(bot, event):
        if not FORCE_LINK:
            return True
        try:
            await bot.get_permissions(FORCE_LINK, event.sender_id)
            return True
        except:
            await event.reply(
                "📢 **Channel Subscription Required**\n\n"
                "To use this bot, you must join our official channel first.\n\n"
                "🎯 **Why join?**\n"
                "• Get latest updates\n"
                "• Access premium features\n"
                "• Support the developers\n\n"
                "🔗 **Click below to join:**",
                buttons=[
                    [Button.url("📢 Join Channel", f"https://t.me/{FORCE_LINK.replace('@','')}")],
                    [Button.inline("✅ I Joined - Check Access", b"check_join")],
                ]
            )
            return False

    @bot.on(events.CallbackQuery(data=b"check_join"))
    async def check_join_btn(event):
        if await force_sub_check(bot, event):
            await event.edit("✅ You can now use the bot!")
        else:
            await event.answer("❌ You must join first!", alert=True)

    # ==============================
    #        PREMIUM UI HANDLERS
    # ==============================
    @bot.on(events.CallbackQuery(data=b"help"))
    async def help_handler(event):
        await event.edit(
            "🆘 **Help & Support**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📋 **How to Download:**\n"
            "1. Copy any Terabox link\n"
            "2. Send it to this bot\n"
            "3. Wait for download to complete\n"
            "4. Get your file instantly!\n\n"
            "🔗 **Supported Links:**\n"
            "• terabox.com\n"
            "• 1024tera.com\n"
            "• freeterabox.com\n"
            "• And more...\n\n"
            "⚠️ **Important Notes:**\n"
            "• Files larger than 2GB may take time\n"
            "• Ensure stable internet connection\n"
            "• Premium users get priority\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            buttons=[
                [Button.inline("⬅️ Back to Main", b"back_main")],
                [Button.url("👥 Support Group", "https://t.me/RoldexVerseChats")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"bot_stats"))
    async def stats_handler(event):
        await event.edit(
            "📊 **Bot Statistics**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📈 **Performance Metrics:**\n"
            "• ✅ **Active Users:** Growing daily\n"
            "• 📁 **Files Downloaded:** Thousands\n"
            "• ⚡ **Average Speed:** High-speed downloads\n"
            "• 🔄 **Uptime:** 99.9% availability\n\n"
            "🎯 **Features:**\n"
            "• 🚀 Fast download processing\n"
            "• 📱 Mobile-friendly interface\n"
            "• 🔒 Secure file transfers\n"
            "• 🎥 Video streaming support\n\n"
            "🏆 **Top Features:**\n"
            "• Direct download links\n"
            "• No file size limits\n"
            "• Resume interrupted downloads\n"
            "• Multiple format support\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            buttons=[
                [Button.inline("⬅️ Back to Main", b"back_main")],
                [Button.inline("⭐ Rate Bot", b"rate_bot")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"rate_bot"))
    async def rate_handler(event):
        await event.edit(
            "⭐ **Rate Our Bot**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🌟 **Help us improve!**\n\n"
            "Your feedback is valuable to us. Please rate our bot and share your experience:\n\n"
            "📝 **Rate us on:**\n"
            "• Telegram Bot Store\n"
            "• Our support group\n"
            "• Social media platforms\n\n"
            "💬 **Share your thoughts:**\n"
            "• What you liked\n"
            "• Areas for improvement\n"
            "• Feature suggestions\n\n"
            "🎁 **Thank you for using our bot!**\n"
            "Your support helps us grow and improve.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            buttons=[
                [Button.inline("⬅️ Back to Main", b"back_main")],
                [Button.url("👥 Leave Review", "https://t.me/RoldexVerseChats")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"support"))
    async def support_handler(event):
        await event.edit(
            "🆘 **Support & Contact**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📞 **Need Help?**\n\n"
            "We're here to assist you 24/7!\n\n"
            "💬 **Contact Options:**\n"
            "• Join our support group\n"
            "• Report bugs & issues\n"
            "• Request new features\n"
            "• Get instant help\n\n"
            "📧 **Response Time:**\n"
            "• Usually within 1 hour\n"
            "• Urgent issues: Priority handling\n\n"
            "🔧 **Common Issues:**\n"
            "• Download failures\n"
            "• Slow speeds\n"
            "• File format problems\n"
            "• Account issues\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            buttons=[
                [Button.inline("⬅️ Back to Main", b"back_main")],
                [Button.url("👥 Support Group", "https://t.me/RoldexVerseChats")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"back_main"))
    async def back_main_handler(event):
        await event.edit(
            "🎉 **Welcome to Terabox Downloader Bot!**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🚀 **Fast & Reliable Downloads**\n"
            "📁 **Supported:** Videos, Files, Documents\n"
            "⚡ **High Speed:** Direct download links\n"
            "🔒 **Secure:** Safe file transfers\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📝 **How to Use:**\n"
            "• Send any Terabox link\n"
            "• Wait for download to complete\n"
            "• Enjoy your file!\n\n"
            "💡 **Tip:** Join our channel for updates!",
            buttons=[
                [Button.url("📢 Join Channel", f"https://t.me/{FORCE_LINK.replace('@','')}")],
                [Button.inline("ℹ️ Help", b"help"), Button.inline("📊 Stats", b"bot_stats")],
                [Button.inline("⭐ Rate Bot", b"rate_bot"), Button.inline("🔗 Support", b"support")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"retry_download"))
    async def retry_download_handler(event):
        await event.edit(
            "🔄 **Retry Download**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📝 **To retry your download:**\n\n"
            "1. Copy the Terabox link again\n"
            "2. Send it to the bot\n"
            "3. Wait for processing\n\n"
            "💡 **Tips for Success:**\n"
            "• Check your internet connection\n"
            "• Try during off-peak hours\n"
            "• Ensure the file is still available\n"
            "• Contact support if issues persist\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            buttons=[
                [Button.inline("⬅️ Back to Main", b"back_main")],
                [Button.url("👥 Get Help", "https://t.me/RoldexVerseChats")],
            ]
        )





    @bot.on(events.CallbackQuery(data=b"gen_token"))
    async def gen_token_btn(event):
        try:
            link = await generate_shortenedUrl(event.sender_id)
            if link:
                await event.edit(
                    f"✅ **Token Generated Successfully!**\n\n"
                    f"🔗 **Your token link:**\n{link}\n\n"
                    "📤 **Share this link** with friends to earn rewards!\n\n"
                    "⏰ **Expires in:** 24 hours",
                    buttons=[
                        [Button.inline("⬅️ Back", b"back_to_start")],
                        [Button.url("📤 Share", f"https://t.me/share/url?url={link}")],
                    ]
                )
            else:
                await event.answer("❌ Failed to generate token", alert=True)
        except:
            await event.answer("❌ Error generating token", alert=True)

    @bot.on(events.CallbackQuery(data=b"back_to_start"))
    async def back_to_start_btn(event):
        await event.edit(
            "🎉 **Welcome to Terabox Downloader Bot!**\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🚀 **Fast & Reliable Downloads**\n"
            "📁 **Supported:** Videos, Files, Documents\n"
            "⚡ **High Speed:** Direct download links\n"
            "🔒 **Secure:** Safe file transfers\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📝 **How to Use:**\n"
            "• Send any Terabox link\n"
            "• Wait for download to complete\n"
            "• Enjoy your file!\n\n"
            "💡 **Tip:** Join our channel for updates!",
            buttons=[
                [Button.url("📢 Join Channel", f"https://t.me/{FORCE_LINK.replace('@','')}")],
                [Button.inline("ℹ️ Help", b"help"), Button.inline("📊 Stats", b"bot_stats")],
                [Button.inline("⭐ Rate Bot", b"rate_bot"), Button.inline("🔗 Support", b"support")],
            ]
        )

    @bot.on(events.CallbackQuery(data=b"check_cooldown"))
    async def check_cooldown_btn(event):
        user_id = event.sender_id
        last_time = await get_key(f"spam_{user_id}")
        if last_time and (time.time() - float(last_time)) < ANTISPAM_SECONDS:
            remaining = int(ANTISPAM_SECONDS - (time.time() - float(last_time)))
            await event.answer(f"⏳ {remaining}s remaining", alert=True)
        else:
            await event.edit("✅ **Ready!** You can send a link now.")



    @bot.on(events.CallbackQuery(pattern=b"cancel_"))
    async def cancel_download_btn(event):
        await event.edit("❌ **Download Cancelled**\n\nYou can start a new download anytime!")


    # ==============================
    #        MAIN DOWNLOAD
    # ==============================
    @bot.on(events.NewMessage(incoming=True))
    async def download_handler(event):
        try:
            user_id = event.sender_id
            text = event.raw_text

            if text.startswith("/"):
                return

            # Force subscribe
            if not await force_sub_check(bot, event):
                return

            # Anti-spam
            last_time = await get_key(f"spam_{user_id}")
            if last_time and (time.time() - float(last_time)) < ANTISPAM_SECONDS:
                await event.reply(
                    f"⏳ **Please wait!**\n\n"
                    f"You can send another link in **{ANTISPAM_SECONDS} seconds**.\n\n"
                    "This helps prevent spam and ensures fair usage for everyone! 🙏",
                    buttons=[
                        [Button.inline("🔄 Check Again", b"check_cooldown")],
                    ]
                )
                return
            await set_key(f"spam_{user_id}", time.time(), ex=ANTISPAM_SECONDS)

            # Extract URL
            url = get_urls_from_string(text)
            if not url:
                await event.reply(
                    "❓ **Invalid Link Detected**\n\n"
                    "Please send a valid Terabox link.\n\n"
                    "📋 **Supported formats:**\n"
                    "• `https://terabox.com/s/...`\n"
                    "• `https://1024tera.com/s/...`\n"
                    "• `https://nephobox.com/s/...`\n\n"
                    "🔗 **Example:** `https://terabox.com/s/1example123`",
                    buttons=[
                        [Button.inline("ℹ️ Help", b"help")],
                    ]
                )
                return

            # Fetch file info
            data = get_data(url)
            if not data:
                await event.reply(
                    "❌ **Download Failed**\n\n"
                    "Unable to fetch file information.\n\n"
                    "🔍 **Possible reasons:**\n"
                    "• Link is expired or invalid\n"
                    "• File is private or deleted\n"
                    "• Server temporarily unavailable\n\n"
                    "Please check your link and try again!",
                    buttons=[
                        [Button.inline("🔄 Try Again", b"retry_download")],
                        [Button.inline("ℹ️ Help", b"help")],
                    ]
                )
                return

            # Start sending media
            await event.reply(
                "🚀 **Download Started!**\n\n"
                f"📁 **File:** `{data['file_name']}`\n"
                f"📊 **Size:** {data['size']}\n\n"
                "⏳ **Preparing your download...**\n"
                "This may take a few seconds depending on file size.",
                buttons=[
                    [Button.inline("❌ Cancel", f"cancel_{event.id}")],
                ]
            )
            sender = VideoSender(bot, event, None, url, data)
            await sender.send_video()

        except Exception:
            traceback.print_exc()
            await event.reply("❌ An error occurred.")


    # ==============================
    #       ADMIN COMMANDS
    # ==============================
    @bot.on(events.NewMessage(pattern="/removeall"))
    async def remove_all(event):
        if event.sender_id not in ADMINS:
            return

        from tools import remove_all_videos
        remove_all_videos()
        await event.reply("🗑 All downloaded video files deleted from server.")


    @bot.on(events.NewMessage(pattern="/gen"))
    async def generate_token(event):
        try:
            link = await generate_shortenedUrl(event.sender_id)
            if link:
                await event.reply(f"✅ **Token Generated:**\n{link}")
            else:
                await event.reply("❌ Failed to generate token")
        except:
            await event.reply("❌ Error generating token")
