
import random

from pyrogram import filters
from pyrogram.types import ChatJoinRequest

from VIVAANXMUSIC import app
from config import START_VIDS


@app.on_chat_join_request()
async def join_request_welcome(client, request: ChatJoinRequest):

    user = request.from_user

    try:
        print(
            f"[JOIN REQUEST] Received from {user.id}"
        )

        chat_id = request.user_chat_id

        print(f"[JOIN REQUEST] User chat ID: {chat_id}")

        await client.send_message(
            chat_id=chat_id,
            text=(
                f"🎉 Welcome {user.mention}!\n\n"
                f"Your join request for "
                f"{request.chat.title} has been received. ✅\n\n"
                f"Enjoy unlimited music! 🎧"
            ),
        )

        print(
            f"[JOIN REQUEST] DM SENT SUCCESSFULLY: {user.id}"
        )

    except Exception as e:
        print(
            f"[JOIN REQUEST ERROR] {type(e).__name__}: {e}"
        )
        
