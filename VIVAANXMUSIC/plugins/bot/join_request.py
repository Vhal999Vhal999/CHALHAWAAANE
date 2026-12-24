"""Reliable join-request DM and logger notifications for VIVAANXMUSIC."""
from html import escape

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.logging import LOGGER

log = LOGGER(__name__)


def _keyboard():
    rows = []
    username = getattr(app, "username", None)
    if username:
        rows.append([
            InlineKeyboardButton(
                "➕ ADD ME TO YOUR GROUP",
                url=f"https://t.me/{username}?startgroup=true",
            )
        ])

    support = getattr(config, "SUPPORT_CHAT", None)
    updates = getattr(config, "SUPPORT_CHANNEL", None)
    links = []
    if support and support.startswith(("https://", "http://")):
        links.append(InlineKeyboardButton("💬 SUPPORT", url=support))
    if updates and updates.startswith(("https://", "http://")):
        links.append(InlineKeyboardButton("📢 UPDATES", url=updates))
    if links:
        rows.append(links)
    return InlineKeyboardMarkup(rows) if rows else None


@app.on_chat_join_request()
async def join_request_handler(client, request):
    """Contact the requester using Telegram's temporary request chat ID."""
    user = getattr(request, "from_user", None)
    chat = getattr(request, "chat", None)
    if not user or not chat or getattr(user, "is_bot", False):
        return

    user_id = user.id
    chat_id = chat.id
    user_name = escape(" ".join(
        part for part in (user.first_name, user.last_name) if part
    ) or "Telegram User")
    chat_name = escape(getattr(chat, "title", None) or "your group")
    username = f"@{escape(user.username)}" if user.username else "Not set"

    # Bot API provides user_chat_id for a limited period on join-request updates.
    # If the library/version does not expose it, try the normal user ID as a
    # fallback (this fallback works only if the user has already started the bot).
    request_chat_id = getattr(request, "user_chat_id", None)
    dm_chat_id = request_chat_id or user_id

    dm_sent = False
    try:
        await client.send_message(
            chat_id=dm_chat_id,
            text=(
                "✨ <b>JOIN REQUEST RECEIVED</b>\n\n"
                f"Hello {escape(user.first_name or 'there')},\n"
                f"Your request to join <b>{chat_name}</b> has been received.\n"
                "The group admins will review your request.\n\n"
                "Thank you! 💖"
            ),
            reply_markup=_keyboard(),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
        dm_sent = True
        log.info(
            "JOIN_REQUEST_DM_SENT user_id=%s request_chat_id=%s group_id=%s",
            user_id, request_chat_id, chat_id,
        )
    except Exception as exc:
        log.warning(
            "JOIN_REQUEST_DM_FAILED user_id=%s request_chat_id=%s "
            "used_chat_id=%s error=%s: %s",
            user_id, request_chat_id, dm_chat_id, type(exc).__name__, exc,
        )

    # Send the admin log regardless of DM success/failure.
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
                    f"📩 <b>DM:</b> {'Sent' if dm_sent else 'Failed; check Heroku logs'}"
                ),
                parse_mode=ParseMode.HTML,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("👤 OPEN USER", url=f"tg://user?id={user_id}")
                ]]),
                disable_web_page_preview=True,
            )
        except Exception as exc:
            log.warning(
                "JOIN_REQUEST_LOG_FAILED group_id=%s error=%s: %s",
                chat_id, type(exc).__name__, exc,
            )
