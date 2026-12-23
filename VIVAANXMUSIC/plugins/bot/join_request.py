# =======================================================
# JOIN REQUEST -> PRIVATE WELCOME
# Queenupdate / VIVAANXMUSIC
# =======================================================

import html
import random

from pyrogram import filters
from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup

import config
from VIVAANXMUSIC import app, LOGGER
from VIVAANXMUSIC.button_styles import primary_button, success_button
from config import START_VIDS
from strings import get_string


@app.on_chat_join_request()
async def join_request_welcome(client, request: ChatJoinRequest):
    """Send a private welcome when Telegram delivers a join-request update."""
    user = getattr(request, "from_user", None)
    if not user:
        LOGGER("JOIN_REQUEST").warning("Join request received without from_user.")
        return

    chat = getattr(request, "chat", None)
    chat_id = getattr(request, "user_chat_id", None)
    if not chat_id:
        # Fallback works only if the user has already opened the bot privately.
        chat_id = user.id

    group_title = html.escape(getattr(chat, "title", None) or "THIS GROUP")
    language = "en"

    # Use the default language directly: a join-request event must not depend
    # on MongoDB being available just to send the welcome message.
    try:
        _ = get_string(language)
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
    except Exception as ex:
        LOGGER("JOIN_REQUEST").error(
            "Could not build welcome buttons: %s", ex
        )
        keyboard = None

    caption = (
        f"<b>❏ ˹ᴡєʟᴄᴏϻє, {user.mention} 🇮🇳˼</b>\n\n"
        f"˹ʏᴏᴜʀ ʀєǫᴜєsᴛ ᴛᴏ ᴊᴏɪη <b>{group_title}</b> "
        f"ʜᴀs ʙєєη ʀєᴄєɪᴠєᴅ˼ ✅\n\n"
        f"˹єηᴊσʏ ᴜηʟɪϻɪᴛєᴅ ϻᴜsɪᴄ ᴀηᴅ ᴠɪʙєs˼ 🎧\n\n"
        f"❏ ʜɪɢʜ ǫᴜᴀʟɪᴛʏ ϻᴜsɪᴄ 🎶\n"
        f"❏ ғᴀsᴛ & sϻᴏᴏᴛʜ ᴘʟᴀʏʙᴀᴄᴋ ♡\n"
        f"❏ sᴛᴀʙʟє ϻᴜsɪᴄ єxᴘєʀɪєηᴄє ✨\n\n"
        f"˹ᴜsє /start ᴛᴏ ʙєɢɪη˼"
    )

    LOGGER("JOIN_REQUEST").info(
        "Join request received: user_id=%s chat_id=%s private_chat_id=%s",
        user.id,
        getattr(chat, "id", None),
        chat_id,
    )

    try:
        await client.send_photo(
            chat_id=chat_id,
            photo=random.choice(START_VIDS),
            caption=caption,
            reply_markup=keyboard,
        )
        LOGGER("JOIN_REQUEST").info(
            "Private welcome sent to user_id=%s", user.id
        )
    except Exception as photo_error:
        LOGGER("JOIN_REQUEST").warning(
            "Welcome photo failed for user_id=%s: %s. Trying text fallback.",
            user.id,
            photo_error,
        )
        try:
            await client.send_message(
                chat_id=chat_id,
                text=caption,
                reply_markup=keyboard,
            )
            LOGGER("JOIN_REQUEST").info(
                "Text fallback sent to user_id=%s", user.id
            )
        except Exception as send_error:
            LOGGER("JOIN_REQUEST").error(
                "Could not privately message user_id=%s: %s",
                user.id,
                send_error,
            )
