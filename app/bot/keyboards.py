from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def action_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🎥 Stream", callback_data="action:stream"),
                InlineKeyboardButton(text="⬇️ Download", callback_data="action:download"),
            ]
        ]
    )


def upgrade_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Daily", callback_data="plan:daily")],
            [InlineKeyboardButton(text="Weekly", callback_data="plan:weekly")],
            [InlineKeyboardButton(text="Monthly", callback_data="plan:monthly")],
            [InlineKeyboardButton(text="Lifetime", callback_data="plan:lifetime")],
        ]
    )
