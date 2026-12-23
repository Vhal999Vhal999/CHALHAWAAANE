# =======================================================
# JOIN REQUEST -> PRIVATE WELCOME
# Adapted for Queenupdate / VIVAANXMUSIC
# =======================================================

import html
import random

from pyrogram import enums
from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.button_styles import primary_button, success_button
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

        # Telegram provides user_chat_id so the bot can contact a requester
        # for a limited period after the join request is received.
        user_chat_id = getattr(request, "user_chat_id", None) or user.id
        group_title = html.escape(request.chat.title or "THIS GROUP")

        caption = (
            f"<b>❏ ˹ᴡєʟᴄᴏϻє, {user.mention} 🇮🇳˼</b>\n\n"
            f"˹ʏᴏᴜʀ ʀєǫᴜєsᴛ ᴛᴏ ᴊᴏɪη "
            f"<b>{group_title}</b> ʜᴀs ʙєєη ʀєᴄєɪᴠєᴅ˼ ✅\n\n"
            f"˹єηᴊσʏ ᴜηʟɪϻɪᴛєᴅ ϻᴜsɪᴄ ᴀηᴅ ᴠɪʙєs˼ 🎧\n\n"
            f"❏ ʜɪɢʜ ǫᴜᴀʟɪᴛʏ ϻᴜsɪᴄ 🎶\n"
            f"❏ ғᴀsᴛ & sϻᴏᴏᴛʜ ᴘʟᴀʏʙᴀᴄᴋ ♡\n"
            f"❏ sᴛᴀʙʟє ϻᴜsɪᴄ єxᴘєʀɪєηᴄє ✨\n\n"
            f"˹ᴜsє /start ᴛᴏ ʙєɢɪη˼"
        )

        keyboard = InlineKeyboardMarkup(
            [
                [
                    primary_button(
                        text=_["S_B_3"],
                        callback_data="open_help",
                    )
                ],
                [
                    success_button(
                        text=_["S_B_2"],
                        url=config.SUPPORT_CHANNEL,
                    ),
                    success_button(
                        text=_["S_B_4"],
                        url=config.SUPPORT_CHAT,
                    ),
                ],
            ]
        )

        await app.send_photo(
            chat_id=user_chat_id,
            photo=random.choice(config.START_VIDS),
            has_spoiler=True,
            caption=caption,
            reply_markup=keyboard,
        )

    except Exception as ex:
        print(f"[JOIN REQUEST] {type(ex).__name__}: {ex}")
