import time
from pyrogram import Client, filters
from pyrogram.types import Message
from VIVAANXMUSIC.misc import _boot_
from VIVAANXMUSIC.logging import LOGGER

logger = LOGGER(__name__)


def _uptime(seconds: int) -> str:
    seconds = max(0, int(seconds))
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, seconds = divmod(seconds, 60)
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    if minutes or hours or days:
        parts.append(f"{minutes}m")
    parts.append(f"{seconds}s")
    return " ".join(parts)


@Client.on_message(filters.command("stats"))
async def bot_stats(client: Client, message: Message):
    try:
        uptime = _uptime(time.time() - _boot_)
        chat = message.chat
        user = message.from_user
        stats_text = (
            "🎵 **VIVAANXMUSIC Bot Statistics** 🎵\n\n"
            "📊 **Bot Information:**\n"
            f"├─ Bot: `{client.me.first_name}`\n"
            f"├─ Bot ID: `{client.me.id}`\n"
            f"├─ Current Chat: `{chat.title or chat.first_name or chat.id}`\n"
            f"├─ Chat ID: `{chat.id}`\n"
            f"├─ Requested By: `{user.mention if user else 'Unknown'}`\n"
            f"└─ Uptime: `{uptime}`\n\n"
            "✅ Bot is running!"
        )
        await message.reply_text(stats_text, disable_web_page_preview=True)
    except Exception as e:
        logger.error(f"/stats command failed: {e}")
        await message.reply_text("❌ Stats load nahi ho paaye. Please check Heroku logs.")
