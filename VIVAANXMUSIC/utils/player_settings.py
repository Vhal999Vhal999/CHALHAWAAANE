"""Per-chat player UI preferences.

Thumbnail display defaults to ON and is kept in memory for the running process.
"""
THUMBNAIL_ENABLED = {}


def is_thumbnail_enabled(chat_id: int) -> bool:
    return THUMBNAIL_ENABLED.get(int(chat_id), True)


def toggle_thumbnail(chat_id: int) -> bool:
    chat_id = int(chat_id)
    enabled = not is_thumbnail_enabled(chat_id)
    THUMBNAIL_ENABLED[chat_id] = enabled
    return enabled
