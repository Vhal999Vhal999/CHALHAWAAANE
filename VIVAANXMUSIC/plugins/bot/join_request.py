# =======================================================
# 📩 JOIN REQUEST → PRIVATE WELCOME
#
# Original code ©️ kirti Bots (kirtibots), MIT License
# =======================================================

import html
import random

from pyrogram import enums
from pyrogram.types import (
    ChatJoinRequest,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.plugins.bot.start import VIVAANXMUSIC_PIC
from VIVAANXMUSIC.utils.database import get_lang
from strings import get_string


@app.on_chat_join_request()
async def join_request_welcome(client, request: ChatJoinRequest):
    user = request.from_user

    if not user:
        return

    try:
        language = await get_lang(request.chat.id)
        _ = get_string(language)

        user_chat_id = getattr(request, "user_chat_id", None) or user.id

        group_title = html.escape(request.chat.title or "ᴛʜɪs ɢʀᴏᴜᴘ")

        caption = (
            f"<b>❏ ˹ᴡєʟᴄᴏϻє, {user.mention} 🇮🇳˼</b>\n\n"
            f"˹ʏᴏᴜʀ ʀєǫᴜєsᴛ ᴛᴏ ᴊᴏɪη "
            f"<b>{group_title}</b> ʜᴧs ʙєєη ʀєᴄєɪᴠєᴅ˼ ✅\n\n"
            f"˹єηᴊσʏ ᴜηʟɪϻɪᴛєᴅ ϻᴜsɪᴄ ᴧηᴅ ᴠɪʙєs˼ 🎧\n\n"
            f"❏ ʜɪɢʜ ǫᴜᴧʟɪᴛʏ ϻᴜsɪᴄ 🎶\n"
            f"❏ ғᴧsᴛ & sϻᴏᴏᴛʜ ᴘʟᴧʏʙᴧᴄᴋ ♡\n"
            f"❏ sᴛᴧʙʟє ϻᴜsɪᴄ єxᴘєʀɪєηᴄє ✨\n\n"
            f"˹ᴜsє /start ᴛᴏ ʙєɢɪη˼"
        )

        keyboard = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        text=_["S_B_14"],
                        callback_data="abot_cb",
                        style=enums.ButtonStyle.PRIMARY,
                    )
                ],
                [
                    InlineKeyboardButton(
                        text=_["S_B_6"],
                        url=config.SUPPORT_CHANNEL,
                        style=enums.ButtonStyle.SUCCESS,
                    ),
                    InlineKeyboardButton(
                        text=_["S_B_9"],
                        url=config.SUPPORT_CHAT,
                        style=enums.ButtonStyle.SUCCESS,
                    ),
                ],
            ]
        )

        await app.send_photo(
            chat_id=user_chat_id,
            photo=random.choice(shivi_PIC),
            has_spoiler=True,
            caption=caption,
            reply_markup=keyboard,
        )

    except Exception as ex:
        print(f"[JOIN REQUEST] {ex}")
