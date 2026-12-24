"""
Join-request handler for VIVAANXMUSIC / Queenupdate.

The bot must be an administrator in the group with the
"Invite Users via Link" / "Manage Invite Links" permission.
This handler notifies the requester and the configured LOGGER_ID.
It deliberately does NOT approve or decline requests automatically.
"""
from html import escape

from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from VIVAANXMUSIC import app


def _user_label(user):
    name = escape((user.first_name or "Telegram User").strip())
    if user.last_name:
        name += " " + escape(user.last_name.strip())
    return name


def _request_keyboard():
    rows = [
        [
            InlineKeyboardButton(
                "➕ ADD ME TO YOUR GROUP",
                url=f"https://t.me/{app.username}?startgroup=true",
            )
        ],
        [
            InlineKeyboardButton("💬 SUPPORT", url=config.SUPPORT_CHAT),
            InlineKeyboardButton("📢 UPDATES", url=config.SUPPORT_CHANNEL),
        ],
    ]
    return InlineKeyboardMarkup(rows)


@app.on_chat_join_request()
async def join_request_handler(client, join_request):
    """Send a private acknowledgement and a logger notification."""
    user = join_request.from_user
    chat = join_request.chat

    # Ignore channel/service updates without a normal user, if any.
    if not user or user.is_bot:
        return

    user_name = _user_label(user)
    username = f"@{escape(user.username)}" if user.username else "Not set"
    chat_name = escape(chat.title or "Unknown group")
    chat_id = chat.id
    user_id = user.id

    private_text = (
        f"✨ <b>JOIN REQUEST RECEIVED</b>\n\n"
        f"Hello {user.mention},\n"
        f"Your request to join <b>{chat_name}</b> has been received.\n"
        f"The group admins will review your request.\n\n"
        f"Thank you! 💖"
    )

    # Telegram does not allow a bot to initiate a PM unless the user
    # has started the bot before. Keep the handler alive if PM is blocked.
    try:
        await client.send_message(
            chat_id=user_id,
            text=private_text,
            reply_markup=_request_keyboard(),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
        )
    except Exception as exc:
        print(
            "[JOIN_REQUEST] Could not DM requester "
            f"{user_id}: {type(exc).__name__}: {exc}"
        )

    # Send a reliable admin/log notification.
    try:
        await client.send_message(
            chat_id=config.LOGGER_ID,
            text=(
                "🆕 <b>NEW JOIN REQUEST</b>\n\n"
                f"👤 <b>Name:</b> {user_name}\n"
                f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
                f"🔗 <b>Username:</b> {username}\n"
                f"👥 <b>Group:</b> {chat_name}\n"
                f"🆔 <b>Group ID:</b> <code>{chat_id}</code>\n\n"
                "Please review this request in the group."
            ),
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(
                [[
                    InlineKeyboardButton(
                        "👤 OPEN USER",
                        url=f"tg://user?id={user_id}",
                    )
                ]]
            ),
            disable_web_page_preview=True,
        )
    except Exception as exc:
        print(
            "[JOIN_REQUEST] Logger notification failed: "
            f"{type(exc).__name__}: {exc}"
        )
