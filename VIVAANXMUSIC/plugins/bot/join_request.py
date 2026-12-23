# =======================================================
# JOIN REQUEST -> PRIVATE WELCOME
# Robust handler for Queenupdate / VIVAANXMUSIC
# =======================================================

import html
import random
import logging

from pyrogram.types import ChatJoinRequest, InlineKeyboardMarkup

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.button_styles import primary_button, success_button
from VIVAANXMUSIC.utils.database import get_lang
from strings import get_string

_LOG = logging.getLogger(__name__)


@app.on_chat_join_request()
async def join_request_welcome(client, request: ChatJoinRequest):
    user = request.from_user
    if not user:
        return

    # Telegram supplies user_chat_id specifically for contacting a user
    # after a join request. It is time-limited (about 5 minutes).
    user_chat_id = getattr(request, "user_chat_id", None)
    if not user_chat_id:
        _LOG.warning(
            "[JOIN REQUEST] No user_chat_id received for user %s in chat %s",
            user.id, request.chat.id
        )
        return

    # Language/database lookup must never prevent the welcome message.
    try:
        language = await get_lang(request.chat.id)
        strings = get_string(language)
        help_text = strings.get("S_B_3", "Help")
        channel_text = strings.get("S_B_2", "Updates")
        support_text = strings.get("S_B_4", "Support")
    except Exception:
        _LOG.exception("[JOIN REQUEST] Language lookup failed; using defaults")
        help_text, channel_text, support_text = "Help", "Updates", "Support"

    group_title = html.escape(request.chat.title or "THIS GROUP")
    caption = (
        f"<b>Welcome, {user.mention} 🇮🇳</b>\n\n"
        f"Your request to join <b>{group_title}</b> has been received. ✅\n\n"
        "Enjoy unlimited music and vibes! 🎧\n\n"
        "❏ High quality music 🎶\n"
        "❏ Fast & smooth playback ♡\n"
        "❏ Stable music experience ✨\n\n"
        "Use /start to begin."
    )

    keyboard = InlineKeyboardMarkup([
        [primary_button(text=help_text, callback_data="open_help")],
        [
            success_button(text=channel_text, url=config.SUPPORT_CHANNEL),
            success_button(text=support_text, url=config.SUPPORT_CHAT),
        ],
    ])

    # Try the configured welcome image first. If Telegram rejects the image
    # or the media request fails, still deliver the welcome as plain text.
    try:
        photo = random.choice(config.START_VIDS)
        await client.send_photo(
            chat_id=user_chat_id,
            photo=photo,
            caption=caption,
            reply_markup=keyboard,
        )
        _LOG.info(
            "[JOIN REQUEST] Welcome photo sent to user %s for chat %s",
            user.id, request.chat.id
        )
        return
    except Exception:
        _LOG.exception("[JOIN REQUEST] Photo welcome failed; trying text")

    try:
        await client.send_message(
            chat_id=user_chat_id,
            text=caption,
            reply_markup=keyboard,
            disable_web_page_preview=True,
        )
        _LOG.info(
            "[JOIN REQUEST] Text welcome sent to user %s for chat %s",
            user.id, request.chat.id
        )
    except Exception:
        _LOG.exception(
            "[JOIN REQUEST] Could not DM user %s for chat %s. "
            "Check that the join request update arrived and was handled "
            "within Telegram's user_chat_id time window.",
            user.id, request.chat.id
        )
