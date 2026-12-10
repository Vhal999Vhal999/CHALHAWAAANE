import time
from pyrogram import Client, filters
from pyrogram.types import Message

from VIVAANXMUSIC.utils import bot_sys_stats
from VIVAANXMUSIC.logging import LOGGER

logger = LOGGER(__name__)


@Client.on_message(filters.command("stats"))
async def bot_stats(client: Client, message: Message):
    """Show bot runtime and server statistics."""
    status = await message.reply_text("📊 Collecting bot statistics...")
    try:
        uptime, cpu, ram, disk = await bot_sys_stats()
        me = await client.get_me()
        chat_type = getattr(message.chat.type, "value", str(message.chat.type))
        stats_text = (
            "<b>📊 BOT STATISTICS</b>\n\n"
            f"<b>🤖 Bot:</b> @{me.username or 'N/A'}\n"
            f"<b>🆔 Bot ID:</b> <code>{me.id}</code>\n"
            f"<b>💬 Current Chat:</b> {message.chat.title or 'Private Chat'}\n"
            f"<b>📌 Chat Type:</b> <code>{chat_type}</code>\n\n"
            "<b>⚙️ SERVER STATUS</b>\n"
            f"<b>⏳ Uptime:</b> <code>{uptime}</code>\n"
            f"<b>🖥 CPU:</b> <code>{cpu}</code>\n"
            f"<b>🧠 RAM:</b> <code>{ram}</code>\n"
            f"<b>💾 Disk:</b> <code>{disk}</code>\n\n"
            "<b>✅ Bot is running.</b>"
        )
        await status.edit_text(stats_text, disable_web_page_preview=True)
    except Exception as e:
        logger.error(f"Stats command failed: {e}")
        await status.edit_text("❌ <b>Unable to fetch statistics.</b> Please check Heroku logs.")
