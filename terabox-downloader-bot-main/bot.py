import asyncio
import time
import traceback

from aiogram import Bot, Router, F
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import (
    ADMINS,
    ANTISPAM_SECONDS,
    BOT_USERNAME,
    FORCE_LINK,
)
from redis_db import get_key, set_key
from send_media import VideoSender
from terabox import get_data
from tools import generate_shortenedUrl, get_urls_from_string


router = Router()
active_tasks = {}


def _main_menu_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="ℹ️ Help", callback_data="help"),
                InlineKeyboardButton(text="📊 Stats", callback_data="bot_stats"),
            ],
            [
                InlineKeyboardButton(text="⭐ Rate", callback_data="rate_bot"),
                InlineKeyboardButton(text="💬 Support", callback_data="support"),
            ],
        ]
    )


def _join_channel_kb():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Join Channel",
                    url=f"https://t.me/{FORCE_LINK.replace('@', '')}",
                )
            ],
            [InlineKeyboardButton(text="✅ I Joined - Check Access", callback_data="check_join")],
        ]
    )


async def _force_sub_check(bot: Bot, user_id: int, target: Message):
    if not FORCE_LINK:
        return True
    try:
        member = await bot.get_chat_member(FORCE_LINK, user_id)
        if member.status in ("left", "kicked"):
            raise RuntimeError("User not in channel")
        return True
    except Exception:
        await target.answer(
            "📢 **Channel Subscription Required**\n\n"
            "To use this bot, you must join our official channel first.\n\n"
            "🎯 **Why join?**\n"
            "• Get latest updates\n"
            "• Access premium features\n"
            "• Support the developers\n\n"
            "🔗 **Click below to join:**",
            reply_markup=_join_channel_kb(),
        )
        return False


@router.message(Command("start"))
async def start_cmd(message: Message):
    try:
        msg = message.text or ""
        user_id = message.from_user.id if message.from_user else 0

        if "start token_" in msg:
            token_id = msg.split("token_", 1)[-1].strip()
            value = await get_key(f"token_{token_id}")

            if not value:
                await message.answer("❌ Token expired or invalid.")
                return

            if isinstance(value, bytes):
                value = value.decode("utf-8", errors="ignore")

            uid, _short = value.split("|", 1)
            if str(user_id) == uid:
                await message.answer("🎉 Token verified successfully!")
            else:
                await message.answer("❌ Token does not belong to you.")
            return

        await message.answer(
            "🎯 **Terabox Downloader**\n\n"
            "📥 **Send me any Terabox link**\n"
            "🔗 I'll download it instantly!",
            reply_markup=_main_menu_kb(),
        )
    except Exception:
        traceback.print_exc()


@router.callback_query(F.data == "check_join")
async def check_join_btn(callback: CallbackQuery):
    if not callback.message:
        return
    if await _force_sub_check(callback.bot, callback.from_user.id, callback.message):
        await callback.message.edit_text("✅ You can now use the bot!")
    else:
        await callback.answer("❌ You must join first!", show_alert=True)


@router.callback_query(F.data == "help")
async def help_handler(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "🆘 **Help & Support**\n\n"
        "📋 **How to Download:**\n"
        "1. Copy any Terabox link\n"
        "2. Send it to this bot\n"
        "3. Wait for download to complete\n"
        "4. Get your file instantly!\n\n"
        "🔗 **Supported Links:**\n"
        "• terabox.com\n"
        "• 1024tera.com\n"
        "• freeterabox.com\n"
        "• and more...\n\n"
        "⚠️ **Notes:**\n"
        "• Large files may take time\n"
        "• Use stable internet",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Back to Main", callback_data="back_main")],
                [InlineKeyboardButton(text="👥 Support Group", url="https://t.me/RoldexVerseChats")],
            ]
        ),
    )


@router.callback_query(F.data == "bot_stats")
async def stats_handler(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "📊 **Bot Statistics**\n\n"
        "📈 **Performance Metrics:**\n"
        "• ✅ Active Users: Growing daily\n"
        "• 📁 Files Downloaded: Thousands\n"
        "• ⚡ Average Speed: High\n"
        "• 🔄 Uptime: 99.9%\n\n"
        "🎯 **Top Features:**\n"
        "• Direct download links\n"
        "• Resume interrupted downloads\n"
        "• Multiple format support",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Back to Main", callback_data="back_main")],
                [InlineKeyboardButton(text="⭐ Rate Bot", callback_data="rate_bot")],
            ]
        ),
    )


@router.callback_query(F.data == "rate_bot")
async def rate_handler(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "⭐ **Rate Our Bot**\n\n"
        "Help us improve by sharing feedback.\n\n"
        "Thank you for using our bot!",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Back to Main", callback_data="back_main")],
                [InlineKeyboardButton(text="👥 Leave Review", url="https://t.me/RoldexVerseChats")],
            ]
        ),
    )


@router.callback_query(F.data == "support")
async def support_handler(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "🆘 **Support & Contact**\n\n"
        "We're here to assist you!\n\n"
        "Join our support group for help and updates.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Back to Main", callback_data="back_main")],
                [InlineKeyboardButton(text="👥 Support Group", url="https://t.me/RoldexVerseChats")],
            ]
        ),
    )


@router.callback_query(F.data == "back_main")
async def back_main_handler(callback: CallbackQuery):
    if not callback.message:
        return
    rows = []
    if FORCE_LINK:
        rows.append(
            [
                InlineKeyboardButton(
                    text="📢 Join Channel",
                    url=f"https://t.me/{FORCE_LINK.replace('@','')}",
                )
            ]
        )
    rows.append(
        [
            InlineKeyboardButton(text="ℹ️ Help", callback_data="help"),
            InlineKeyboardButton(text="📊 Stats", callback_data="bot_stats"),
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(text="⭐ Rate Bot", callback_data="rate_bot"),
            InlineKeyboardButton(text="💬 Support", callback_data="support"),
        ]
    )
    await callback.message.edit_text(
        "🎉 **Welcome to Terabox Downloader Bot!**\n\n"
        "🚀 **Fast & Reliable Downloads**\n"
        "📁 **Supported:** Videos, Files, Documents\n"
        "⚡ **High Speed:** Direct download links\n"
        "🔒 **Secure:** Safe file transfers\n\n"
        "📝 **How to Use:**\n"
        "• Send any Terabox link\n"
        "• Wait for download to complete\n"
        "• Enjoy your file!\n\n"
        "💡 **Tip:** Join our channel for updates!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


@router.callback_query(F.data == "retry_download")
async def retry_download_handler(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "🔄 **Retry Download**\n\n"
        "1. Copy the Terabox link again\n"
        "2. Send it to the bot\n"
        "3. Wait for processing\n\n"
        "If issues persist, contact support.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Back to Main", callback_data="back_main")],
                [InlineKeyboardButton(text="👥 Get Help", url="https://t.me/RoldexVerseChats")],
            ]
        ),
    )


@router.callback_query(F.data == "gen_token")
async def gen_token_btn(callback: CallbackQuery):
    try:
        link = await generate_shortenedUrl(callback.from_user.id)
        if link:
            await callback.message.edit_text(
                "✅ **Token Generated Successfully!**\n\n"
                f"🔗 **Your token link:**\n{link}\n\n"
                "📤 **Share this link** with friends to earn rewards!",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="⬅️ Back", callback_data="back_to_start")],
                        [
                            InlineKeyboardButton(
                                text="📤 Share",
                                url=f"https://t.me/share/url?url={link}",
                            )
                        ],
                    ]
                ),
            )
        else:
            await callback.answer("❌ Failed to generate token", show_alert=True)
    except Exception:
        await callback.answer("❌ Error generating token", show_alert=True)


@router.callback_query(F.data == "back_to_start")
async def back_to_start_btn(callback: CallbackQuery):
    if not callback.message:
        return
    await callback.message.edit_text(
        "🎉 **Welcome to Terabox Downloader Bot!**\n\n"
        "🚀 **Fast & Reliable Downloads**\n"
        "📁 **Supported:** Videos, Files, Documents\n"
        "⚡ **High Speed:** Direct download links\n"
        "🔒 **Secure:** Safe file transfers\n\n"
        "📝 **How to Use:**\n"
        "• Send any Terabox link\n"
        "• Wait for download to complete\n"
        "• Enjoy your file!\n\n"
        "💡 **Tip:** Join our channel for updates!",
        reply_markup=_main_menu_kb(),
    )


@router.callback_query(F.data == "check_cooldown")
async def check_cooldown_btn(callback: CallbackQuery):
    user_id = callback.from_user.id
    last_time = await get_key(f"spam_{user_id}")
    if last_time and (time.time() - float(last_time)) < ANTISPAM_SECONDS:
        remaining = int(ANTISPAM_SECONDS - (time.time() - float(last_time)))
        await callback.answer(f"⏳ {remaining}s remaining", show_alert=True)
    else:
        if callback.message:
            await callback.message.edit_text("✅ **Ready!** You can send a link now.")


@router.callback_query(F.data.startswith("cancel_"))
async def cancel_download_btn(callback: CallbackQuery):
    task_id = callback.data.split("_", 1)[1]
    task = active_tasks.pop(task_id, None)
    if task:
        task.cancel()
        if callback.message:
            await callback.message.edit_text("❌ **Download Cancelled**\n\nYou can start a new download anytime!")
    else:
        await callback.answer("No active download found.", show_alert=True)


@router.message(F.text)
async def download_handler(message: Message):
    try:
        text = message.text or ""
        if text.startswith("/"):
            return

        user_id = message.from_user.id

        if not await _force_sub_check(message.bot, user_id, message):
            return

        last_time = await get_key(f"spam_{user_id}")
        if last_time and (time.time() - float(last_time)) < ANTISPAM_SECONDS:
            await message.answer(
                "⏳ **Please wait!**\n\n"
                f"You can send another link in **{ANTISPAM_SECONDS} seconds**.\n\n"
                "This helps prevent spam and ensures fair usage for everyone!",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="🔄 Check Again", callback_data="check_cooldown")]
                    ]
                ),
            )
            return

        await set_key(f"spam_{user_id}", time.time(), ex=ANTISPAM_SECONDS)

        url = get_urls_from_string(text)
        if not url:
            await message.answer(
                "❓ **Invalid Link Detected**\n\n"
                "Please send a valid Terabox link.\n\n"
                "🔗 **Example:** `https://terabox.com/s/1example123`",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[[InlineKeyboardButton(text="ℹ️ Help", callback_data="help")]]
                ),
            )
            return

        data = get_data(url)
        if not data:
            await message.answer(
                "❌ **Download Failed**\n\n"
                "Unable to fetch file information.\n\n"
                "Please check your link and try again!",
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[
                        [
                            InlineKeyboardButton(text="🔄 Try Again", callback_data="retry_download"),
                            InlineKeyboardButton(text="ℹ️ Help", callback_data="help"),
                        ]
                    ]
                ),
            )
            return

        sender = VideoSender(message.bot, message, url, data)
        status = await message.answer(
            "🚀 **Download Started!**\n\n"
            f"📁 **File:** `{data['file_name']}`\n"
            f"📊 **Size:** {data['size']}\n\n"
            "⏳ **Preparing your download...**",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="❌ Cancel", callback_data=f"cancel_{sender.uuid}")]
                ]
            ),
        )

        task = asyncio.create_task(sender.send_video(status))
        active_tasks[sender.uuid] = task
        task.add_done_callback(lambda _t: active_tasks.pop(sender.uuid, None))
    except Exception:
        traceback.print_exc()
        await message.answer("❌ An error occurred.")


@router.message(Command("removeall"))
async def remove_all(message: Message):
    if message.from_user.id not in ADMINS:
        return
    from tools import remove_all_videos

    remove_all_videos()
    await message.answer("🗑 All downloaded video files deleted from server.")


@router.message(Command("gen"))
async def generate_token(message: Message):
    try:
        link = await generate_shortenedUrl(message.from_user.id)
        if link:
            await message.answer(f"✅ **Token Generated:**\n{link}")
        else:
            await message.answer("❌ Failed to generate token")
    except Exception:
        await message.answer("❌ Error generating token")
