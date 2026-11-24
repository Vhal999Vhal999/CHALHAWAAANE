import asyncio
import sys
from pyrogram import Client, errors
from pyrogram.enums import ChatMemberStatus

import config
from ..logging import LOGGER


class JARVIS(Client):
    def __init__(self):
        super().__init__(
            name="VivaanXMusic",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            workers=48,
            max_concurrent_transmissions=7,
        )
        LOGGER(__name__).info("Bot client initialized.")

    async def start(self):
        # Telegram can temporarily time out while importing bot authorization.
        # Retry the initial connection instead of letting one transient timeout
        # immediately crash the Heroku worker.
        last_error = None
        for attempt in range(1, 4):
            try:
                await super().start()
                last_error = None
                break
            except (TimeoutError, asyncio.TimeoutError, ConnectionError, OSError) as exc:
                last_error = exc
                LOGGER(__name__).warning(
                    "Telegram bot authorization connection failed "
                    "(attempt %s/3): %s", attempt, type(exc).__name__
                )
                # Clean up a partially connected session before retrying.
                try:
                    if getattr(self, "is_connected", False):
                        await super().stop()
                except Exception:
                    pass
                if attempt < 3:
                    await asyncio.sleep(5 * attempt)

        if last_error is not None:
            LOGGER(__name__).error(
                "Telegram bot authorization failed after 3 attempts. "
                "Check BOT_TOKEN, API_ID, API_HASH and Heroku outbound "
                "connectivity. Original error: %s", last_error
            )
            raise last_error

        me = await self.get_me()
        self.username, self.id = me.username, me.id
        self.name = f"{me.first_name} {me.last_name or ''}".strip()
        self.mention = me.mention

        try:
            await self.send_message(
                config.LOGGER_ID,
                (
                    f"<u><b>» {self.mention} ʙᴏᴛ sᴛᴀʀᴛᴇᴅ :</b></u>\n\n"
                    f"ɪᴅ : <code>{self.id}</code>\n"
                    f"ɴᴀᴍᴇ : {self.name}\n"
                    f"ᴜsᴇʀɴᴀᴍᴇ : @{self.username}"
                ),
            )
        except (errors.ChannelInvalid, errors.PeerIdInvalid):
            LOGGER(__name__).error("❌ Bot cannot access the log group/channel – add & promote it first!")
            sys.exit()
        except Exception as exc:
            LOGGER(__name__).error(f"❌ Bot has failed to access the log group.\nReason: {type(exc).__name__}")
            sys.exit()

        try:
            member = await self.get_chat_member(config.LOGGER_ID, self.id)
            if member.status != ChatMemberStatus.ADMINISTRATOR:
                LOGGER(__name__).error("❌ Promote the bot as admin in the log group/channel.")
                sys.exit()
        except Exception as e:
            LOGGER(__name__).error(f"❌ Could not check admin status: {e}")
            sys.exit()

        LOGGER(__name__).info(f"✅ Music Bot started as {self.name} (@{self.username})")