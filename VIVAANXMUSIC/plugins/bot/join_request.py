"""Notify users and admins when a group join request is received."""
from html import escape

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ChatJoinRequest

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.logging import LOGGER

log = LOGGER(__name__)


def _safe_url(value, fallback):
    value = (value or fallback).strip()
    return value if value.startswith(("https://", "http://", "tg://")) else fallback


def _keyboard():
    try:
        bot_username = app.me.username
    except Exception:
        bot_username = None
    rows = []
    if bot_username:
        rows.append([InlineKeyboardButton("➕ ADD ME TO YOUR GROUP", url=f"https://t.me/{bot_username}?startgroup=true")])
    support = _safe_url(getattr(config, "SUPPORT_CHAT", None), "https://t.me/")
    updates = _safe_url(getattr(config, "SUPPORT_CHANNEL", None), "https://t.me/")
    rows.append([
        InlineKeyboardButton("💬 SUPPORT", url=support),
        InlineKeyboardButton("📢 UPDATES", url=updates),
    ])
    return InlineKeyboardMarkup(rows)


@app.on_chat_join_request()
async def join_request_handler(client, join_request: ChatJoinRequest):
    user = join_request.from_user
    chat = join_request.chat
    if not user or user.is_bot:
        return

    user_id = user.id
    chat_id = chat.id
    user_name = escape(" ".join(x for x in [user.first_name, user.last_name] if x) or "Telegram User")
    username = f"@{escape(user.username)}" if user.username else "Not set"
    chat_name = escape(chat.title or "Unknown group")

    # Telegram's join-request update includes user_chat_id, which is the
    # temporary private-chat ID intended for contacting this requester.
    # It is not always equal to from_user.id and is only usable for a limited time.
    private_chat_id = getattr(join_request, "user_chat_id", None)
    if private_chat_id:
        try:
            await client.send_message(
                chat_id=private_chat_id,
                text=(
                    f"✨ <b>JOIN REQUEST RECEIVED</b>\n\n"
                    f"Hello {user.mention},\n"
                    f"Your request to join <b>{chat_name}</b> has been received.\n"
                    "The group admins will review your request.\n\n"
                    "Thank you! 💖"
                ),
                reply_markup=_keyboard(),
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            log.info("Join-request DM sent to user_id=%s for chat_id=%s", user_id, chat_id)
        except Exception as exc:
            log.warning(
                "Join-request DM failed for user_id=%s (user_chat_id=%s): %s: %s",
                user_id, private_chat_id, type(exc).__name__, exc,
            )
    else:
        log.warning(
            "Join-request DM unavailable for user_id=%s: Telegram update has no user_chat_id.",
            user_id,
        )

    # Admin/logger notification is independent of whether the private DM succeeds.
    logger_id = getattr(config, "LOGGER_ID", None)
    if logger_id:
        try:
            await client.send_message(
                chat_id=logger_id,
                text=(
                    "🆕 <b>NEW JOIN REQUEST</b>\n\n"
                    f"👤 <b>Name:</b> {user_name}\n"
                    f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
                    f"🔗 <b>Username:</b> {username}\n"
                    f"👥 <b>Group:</b> {chat_name}\n"
                    f"🆔 <b>Group ID:</b> <code>{chat_id}</code>\n"
                    f"📩 <b>Private DM:</b> {'Sent' if private_chat_id else 'Not available (no user_chat_id)'}\n\n"
                    "Please review this request in the group."
                ),
                parse_mode=ParseMode.HTML,
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("👤 OPEN USER", url=f"tg://user?id={user_id}")]]),
                disable_web_page_preview=True,
            )
        except Exception as exc:
            log.warning("Join-request logger notification failed: %s: %s", type(exc).__name__, exc)
