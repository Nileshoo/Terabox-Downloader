import asyncio
import os
from uuid import uuid4

from aiogram import Bot
from aiogram.types import FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup

from config import BOT_USERNAME, PRIVATE_CHAT_ID
from redis_db import db
from tools import download_file, extract_code_from_url


class VideoSender:
    def __init__(self, bot: Bot, message, url: str, data: dict):
        self.bot = bot
        self.message = message
        self.url = url
        self.data = data
        self.uuid = str(uuid4())
        self._download_path = None

    def _build_buttons(self):
        buttons = [
            [
                InlineKeyboardButton(
                    text="🔗 Direct Link",
                    url=f"https://{BOT_USERNAME}.t.me?start={self.uuid}",
                )
            ],
        ]
        if self.data.get("stream_url"):
            buttons.append(
                [InlineKeyboardButton(text="🎥 Watch Online", url=self.data["stream_url"])]
            )
        buttons.append(
            [
                InlineKeyboardButton(text="📢 Channel", url="https://t.me/RoldexVerse"),
                InlineKeyboardButton(
                    text="👥 Support Group", url="https://t.me/RoldexVerseChats"
                ),
            ]
        )
        buttons.append(
            [
                InlineKeyboardButton(text="⭐ Rate Bot", callback_data="rate_bot"),
                InlineKeyboardButton(text="📊 Stats", callback_data="bot_stats"),
            ]
        )
        return InlineKeyboardMarkup(inline_keyboard=buttons)

    def _build_caption(self):
        return (
            "📁 **File Name:** "
            f"`{self.data['file_name']}`\n"
            "📏 **Size:** "
            f"`{self.data['size']}`\n"
            "⚡ **Status:** ✅ **Download Complete!**\n\n"
            "Enjoy your file!"
        )

    async def _send_by_url(self):
        return await self.bot.send_video(
            chat_id=self.message.chat.id,
            video=self.data["direct_link"],
            caption=self._build_caption(),
            reply_to_message_id=self.message.message_id,
            reply_markup=self._build_buttons(),
            supports_streaming=True,
        )

    async def _send_by_upload(self):
        filename = f"{self.uuid}_{self.data['file_name']}"
        self._download_path = await download_file(self.data["direct_link"], filename)
        file = FSInputFile(self._download_path)
        return await self.bot.send_document(
            chat_id=self.message.chat.id,
            document=file,
            caption=self._build_caption(),
            reply_to_message_id=self.message.message_id,
            reply_markup=self._build_buttons(),
        )

    async def _save_forward_file(self, message, shorturl):
        try:
            stored = await self.bot.send_video(
                chat_id=PRIVATE_CHAT_ID,
                video=self.data["direct_link"],
                caption=self._build_caption(),
                supports_streaming=True,
            )
        except Exception:
            try:
                if self._download_path and os.path.exists(self._download_path):
                    stored = await self.bot.send_document(
                        chat_id=PRIVATE_CHAT_ID,
                        document=FSInputFile(self._download_path),
                        caption=self._build_caption(),
                    )
                else:
                    return
            except Exception:
                return

        try:
            await db.set(self.uuid, stored.message_id)
            await db.set(f"mid_{stored.message_id}", self.uuid)
            if shorturl:
                await db.set(shorturl, stored.message_id)
        except Exception:
            pass

    async def send_video(self, status_message=None):
        shorturl = extract_code_from_url(self.url)
        try:
            if status_message:
                await status_message.edit_text("⬆️ Uploading your file...")

            try:
                sent = await self._send_by_url()
            except Exception:
                sent = await self._send_by_upload()

            await self._save_forward_file(sent, shorturl)

            if status_message:
                await status_message.delete()
        except asyncio.CancelledError:
            if status_message:
                await status_message.edit_text("❌ Download Cancelled")
            raise
        finally:
            if self._download_path and os.path.exists(self._download_path):
                try:
                    os.unlink(self._download_path)
                except Exception:
                    pass
