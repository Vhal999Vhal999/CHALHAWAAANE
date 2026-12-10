import platform
from html import escape
from sys import version as pyver

import psutil
from pyrogram import filters
from pyrogram.types import Message
from pyrogram.errors import MessageIdInvalid
from pyrogram import __version__ as pyrover
from pytgcalls.__version__ import __version__ as pytgver

import config
from VIVAANXMUSIC import app
from VIVAANXMUSIC.core.userbot import assistants
from VIVAANXMUSIC.misc import SUDOERS, mongodb
from VIVAANXMUSIC.plugins import ALL_MODULES
from VIVAANXMUSIC.utils.database import get_served_chats, get_served_users, get_sudoers
from VIVAANXMUSIC.utils.decorators.language import language, languageCB
from VIVAANXMUSIC.utils.inline.stats import back_stats_buttons, stats_buttons
from config import BANNED_USERS


def _count_filter(collection, query=None):
    return collection.count_documents(query or {})


async def _stats_counts():
    # Count the same records used by this project's database helpers.
    chats, users, blocked, sudoers = await __import__(
        "asyncio"
    ).gather(
        mongodb.chats.count_documents({"chat_id": {"$lt": 0}}),
        mongodb.tgusersdb.count_documents({"user_id": {"$gt": 0}}),
        mongodb.blockedusers.count_documents({"user_id": {"$gt": 0}}),
        get_sudoers(),
    )
    return chats, users, blocked, len(sudoers)


@app.on_message(filters.command(["stats", "gstats"]) & ~BANNED_USERS)
@language
async def stats_global(client, message: Message, _):
    is_sudo = bool(message.from_user and message.from_user.id in SUDOERS)
    markup = stats_buttons(_, is_sudo)
    caption = _["gstats_2"].format(app.mention)
    # STATS_VID_URL in this repository is actually a JPG. Send as photo;
    # if Telegram cannot fetch it, keep /stats usable with a text fallback.
    try:
        await message.reply_photo(
            photo=config.STATS_VID_URL,
            caption=caption,
            reply_markup=markup,
        )
    except Exception:
        await message.reply_text(caption, reply_markup=markup, disable_web_page_preview=True)


@app.on_callback_query(filters.regex(r"^stats_back") & ~BANNED_USERS)
@languageCB
async def home_stats(client, CallbackQuery, _):
    markup = stats_buttons(
        _, CallbackQuery.from_user.id in SUDOERS
    )
    text = _["gstats_2"].format(app.mention)
    try:
        await CallbackQuery.edit_message_caption(caption=text, reply_markup=markup)
    except Exception:
        try:
            await CallbackQuery.edit_message_text(
                text=text, reply_markup=markup, disable_web_page_preview=True
            )
        except Exception:
            await CallbackQuery.answer("Stats menu is already open.", show_alert=False)


@app.on_callback_query(filters.regex(r"^TopOverall") & ~BANNED_USERS)
@languageCB
async def overall_stats(client, CallbackQuery, _):
    await CallbackQuery.answer()
    markup = back_stats_buttons(_)
    try:
        chats, users, blocked, sudoers = await _stats_counts()
        report = (
            f"📊 **VIVAANXMUSIC BOT STATS**\n\n"
            f"👥 Registered users: `{users:,}`\n"
            f"💬 Registered groups: `{chats:,}`\n"
            f"🤖 Assistants: `{len(assistants)}`\n"
            f"🧩 Loaded modules: `{len(ALL_MODULES)}`\n"
            f"🚫 Blocked users: `{blocked:,}`\n"
            f"⭐ Sudo users: `{sudoers:,}`"
        )
    except Exception as exc:
        report = "❌ Could not load statistics. Please check MongoDB connection and Heroku logs."
        # Log the real exception without exposing database details to users.
        from VIVAANXMUSIC.logging import LOGGER
        LOGGER(__name__).error(f"Overall stats failed: {exc}")
    try:
        await CallbackQuery.edit_message_caption(caption=report, reply_markup=markup)
    except Exception:
        try:
            await CallbackQuery.edit_message_text(
                text=report, reply_markup=markup, disable_web_page_preview=True
            )
        except Exception:
            await CallbackQuery.message.reply_text(report, reply_markup=markup)


@app.on_callback_query(filters.regex(r"^bot_stats_sudo") & ~BANNED_USERS)
@languageCB
async def bot_stats(client, CallbackQuery, _):
    if CallbackQuery.from_user.id not in SUDOERS:
        return await CallbackQuery.answer(_["gstats_4"], show_alert=True)
    await CallbackQuery.answer()
    markup = back_stats_buttons(_)
    try:
        cpu_physical = psutil.cpu_count(logical=False) or 0
        cpu_logical = psutil.cpu_count(logical=True) or 0
        ram = psutil.virtual_memory().total / (1024 ** 3)
        disk = psutil.disk_usage("/")
        db = await mongodb.command("dbstats")
        chats, users, blocked, sudoers = await _stats_counts()
        text = (
            f"🖥 **{app.mention} SYSTEM STATS**\n\n"
            f"🧩 Modules: `{len(ALL_MODULES)}`\n"
            f"🤖 Assistants: `{len(assistants)}`\n"
            f"👥 Users: `{users:,}`\n"
            f"💬 Groups: `{chats:,}`\n"
            f"🚫 Blocked users: `{blocked:,}`\n"
            f"⭐ Sudo users: `{sudoers:,}`\n\n"
            f"💻 Platform: `{platform.system()}`\n"
            f"🐍 Python: `{pyver.split()[0]}`\n"
            f"📦 Pyrogram: `{pyrover}`\n"
            f"📡 PyTgCalls: `{pytgver}`\n"
            f"🧠 RAM: `{ram:.2f} GB`\n"
            f"⚙️ CPU cores: `{cpu_physical}/{cpu_logical}`\n"
            f"💽 Disk: `{disk.used / 1024**3:.2f}/{disk.total / 1024**3:.2f} GB`\n"
            f"🗄 Mongo objects: `{db.get('objects', 0):,}`\n"
            f"📚 Mongo collections: `{db.get('collections', 0):,}`"
        )
    except Exception as exc:
        from VIVAANXMUSIC.logging import LOGGER
        LOGGER(__name__).error(f"Sudo stats failed: {exc}")
        text = "❌ Could not load system statistics. Check MongoDB connection and Heroku logs."
    try:
        await CallbackQuery.edit_message_caption(caption=text, reply_markup=markup)
    except Exception:
        try:
            await CallbackQuery.edit_message_text(
                text=text, reply_markup=markup, disable_web_page_preview=True
            )
        except Exception:
            await CallbackQuery.message.reply_text(text, reply_markup=markup)
