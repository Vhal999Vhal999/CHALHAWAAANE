"""Send a styled private welcome message to users who request to join a group."""

import html
import random

from pyrogram import filters
from pyrogram.types import ChatJoinRequest, InlineKeyboardButton, InlineKeyboardMarkup

from VIVAANXMUSIC import app
from config import BOT_USERNAME, START_VIDS, SUPPORT_CHANNEL, SUPPORT_CHAT


@app.on_chat_join_request()
async def send_join_request_welcome(client, request: ChatJoinRequest):
    """DM the applicant when Telegram delivers a new chat join request."""
    user = request.from_user
    chat = request.chat

    # Telegram grants bots a temporary private-chat ID for join-request
    # applicants. It can work even when the applicant has not /started the bot.
    # Fall back to the regular user ID for library versions without this field.
    target_chat_id = getattr(request, "user_chat_id", None) or user.id

    first_name = html.escape(user.first_name or "Music Lover")
    group_name = html.escape(chat.title or "our group")
    bot_link = f"https://t.me/{BOT_USERNAME}?start=join_{chat.id}"

    caption = (
        f"<b>Welcome, {first_name}!</b>\n\n"
        f"Your request to join <b>{group_name}</b> has been received.\n\n"
        f"While you wait, explore <b>our music bot</b>.\n\n"
        "• High Quality Music\n"
        "• Fast &amp; Smooth Playback\n"
        "• Stable Experience\n\n"
        "Use /start to begin."
    )

    keyboard = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("↗  TAP TO VERIFY", url=bot_link)],
            [
                InlineKeyboardButton("↗  UPDATE", url=SUPPORT_CHANNEL),
                InlineKeyboardButton("↗  SUPPORT", url=SUPPORT_CHAT),
            ],
        ]
    )

    try:
        await client.send_photo(
            chat_id=target_chat_id,
            photo=random.choice(START_VIDS),
            caption=caption,
            reply_markup=keyboard,
        )
    except Exception as exc:
        # A private message may still be unavailable if Telegram's temporary
        # join-request contact window has expired or the bot is blocked.
        print(
            f"Join-request DM failed for user {user.id} "
            f"from chat {chat.id}: {exc}"
        )
