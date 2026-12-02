#
# Thumbnail generator - compatible with Queenupdate/AloneMusic-style callers.
#

import asyncio
import os
import re

import aiohttp
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from config import YOUTUBE_IMG_URL


def changeImageSize(maxWidth, maxHeight, image):
    """Resize to fit the requested canvas without changing aspect ratio."""
    image.thumbnail((maxWidth, maxHeight), Image.Resampling.LANCZOS)
    return image


async def _youtube_thumbnail_data(videoid):
    title = "YouTube Music"
    duration = "Unknown"
    views = "Unknown Views"
    thumbnail = f"https://i.ytimg.com/vi/{videoid}/hqdefault.jpg"

    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(
        timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}
    ) as session:
        try:
            async with session.get(
                "https://www.youtube.com/oembed",
                params={
                    "url": f"https://www.youtube.com/watch?v={videoid}",
                    "format": "json",
                },
            ) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    title = data.get("title") or title
        except Exception:
            pass

        for candidate in (
            f"https://i.ytimg.com/vi/{videoid}/maxresdefault.jpg",
            f"https://i.ytimg.com/vi/{videoid}/hqdefault.jpg",
        ):
            try:
                async with session.get(candidate) as resp:
                    if resp.status == 200:
                        content = await resp.read()
                        if content:
                            # Reject YouTube's tiny "maxres unavailable" placeholder.
                            with Image.open(__import__("io").BytesIO(content)) as check:
                                if check.width > 120 and check.height > 90:
                                    thumbnail = candidate
                                    break
            except Exception:
                continue

    title = re.sub(r"\s+", " ", title).strip() or "YouTube Music"
    return title, duration, views, thumbnail


def _font(paths, size):
    for path in paths:
        if os.path.isfile(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _build_thumbnail(image_bytes, title, duration, views, output_file):
    import io

    with Image.open(io.BytesIO(image_bytes)) as source:
        youtube = source.convert("RGB")

    # Always create the exact 1280x720 canvas expected by the layout.
    background = ImageOps.fit(
        youtube, (1280, 720), method=Image.Resampling.LANCZOS
    )
    background = background.filter(ImageFilter.GaussianBlur(20))
    background = ImageEnhance.Brightness(background).enhance(0.4).convert("RGBA")

    GLOW_COLOR = "#ff0099"
    BORDER_COLOR = "#FF1493"

    thumb_width, thumb_height = 840, 460
    youtube_thumb = ImageOps.fit(
        youtube, (thumb_width, thumb_height), method=Image.Resampling.LANCZOS
    ).convert("RGBA")

    mask = Image.new("L", (thumb_width, thumb_height), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, thumb_width, thumb_height), radius=20, fill=255
    )
    youtube_thumb.putalpha(mask)

    center_x, center_y = 640, 300
    thumb_x = center_x - thumb_width // 2
    thumb_y = center_y - thumb_height // 2
    thumb_x2, thumb_y2 = thumb_x + thumb_width, thumb_y + thumb_height

    glow_layer = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    ImageDraw.Draw(glow_layer).rounded_rectangle(
        (thumb_x - 20, thumb_y - 20, thumb_x2 + 20, thumb_y2 + 20),
        radius=30,
        fill=GLOW_COLOR,
    )
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(30))
    background = Image.alpha_composite(background, glow_layer)

    border_layer = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    ImageDraw.Draw(border_layer).rounded_rectangle(
        (thumb_x - 5, thumb_y - 5, thumb_x2 + 5, thumb_y2 + 5),
        radius=25,
        fill=BORDER_COLOR,
    )
    background = Image.alpha_composite(background, border_layer)
    background.alpha_composite(youtube_thumb, (thumb_x, thumb_y))

    draw = ImageDraw.Draw(background)
    title_font = _font(
        (
            "VIVAANXMUSIC/assets/thumb/font.ttf",
            "AloneMusic/assets/font.ttf",
            "VIVAANXMUSIC/assets/font.ttf",
        ),
        45,
    )
    details_font = _font(
        (
            "VIVAANXMUSIC/assets/thumb/font2.ttf",
            "AloneMusic/assets/font2.ttf",
            "VIVAANXMUSIC/assets/font2.ttf",
        ),
        30,
    )
    watermark_font = _font(
        (
            "VIVAANXMUSIC/assets/thumb/font2.ttf",
            "AloneMusic/assets/font2.ttf",
            "VIVAANXMUSIC/assets/font2.ttf",
        ),
        25,
    )

    title = str(title or "YouTube Music")
    if len(title) > 45:
        title = title[:42] + "..."

    def text_width(value, font):
        try:
            return draw.textlength(value, font=font)
        except Exception:
            return draw.textbbox((0, 0), value, font=font)[2]

    title_width = text_width(title, title_font)
    text_y = min(thumb_y2 + 50, 650)
    draw.text(
        ((1280 - title_width) / 2, text_y),
        title,
        fill="white",
        font=title_font,
        stroke_width=1,
        stroke_fill="black",
    )

    stats = f"YouTube : {views} | Time : {duration} | Player : @Kittuxmusic121bot"
    stats_width = text_width(stats, details_font)
    if stats_width > 1220:
        stats = stats[: max(20, int(len(stats) * 1220 / stats_width) - 3)] + "..."
        stats_width = text_width(stats, details_font)
    draw.text(
        ((1280 - stats_width) / 2, text_y + 70),
        stats,
        fill=BORDER_COLOR,
        font=details_font,
        stroke_width=1,
        stroke_fill="black",
    )


    background.convert("RGB").save(output_file, "PNG", optimize=True)


async def get_thumb(videoid, user_id=None):
    """
    Generate the player's thumbnail.

    user_id is optional for older callers and accepted for Queenupdate callers
    that invoke get_thumb(videoid, user_id).
    """
    os.makedirs("cache", exist_ok=True)
    safe_videoid = re.sub(r"[^A-Za-z0-9_-]", "_", str(videoid))
    cached_file = os.path.join("cache", f"{safe_videoid}.png")
    temp_file = os.path.join("cache", f"thumb_{safe_videoid}.jpg")

    if os.path.isfile(cached_file) and os.path.getsize(cached_file) > 0:
        return cached_file

    try:
        title, duration, views, thumbnail_url = await _youtube_thumbnail_data(videoid)

        timeout = aiohttp.ClientTimeout(total=20)
        async with aiohttp.ClientSession(
            timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}
        ) as session:
            async with session.get(thumbnail_url) as resp:
                if resp.status != 200:
                    return YOUTUBE_IMG_URL
                image_bytes = await resp.read()

        if not image_bytes:
            return YOUTUBE_IMG_URL

        await asyncio.to_thread(
            _build_thumbnail,
            image_bytes,
            title,
            duration,
            views,
            cached_file,
        )
        if os.path.isfile(cached_file) and os.path.getsize(cached_file) > 0:
            return cached_file

    except Exception:
        import logging
        logging.getLogger(__name__).exception(
            "Thumbnail generation failed for video %s", videoid
        )
    finally:
        try:
            if os.path.isfile(temp_file):
                os.remove(temp_file)
        except OSError:
            pass

    return YOUTUBE_IMG_URL


async def get_qthumb(vidid):
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with aiohttp.ClientSession(
            timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}
        ) as session:
            for thumbnail in (
                f"https://i.ytimg.com/vi/{vidid}/maxresdefault.jpg",
                f"https://i.ytimg.com/vi/{vidid}/hqdefault.jpg",
            ):
                try:
                    async with session.get(thumbnail) as resp:
                        if resp.status == 200:
                            content = await resp.read()
                            if content:
                                return thumbnail
                except Exception:
                    continue
        return YOUTUBE_IMG_URL
    except Exception:
        import logging
        logging.getLogger(__name__).exception(
            "Thumbnail lookup failed for video %s", vidid
        )
        return YOUTUBE_IMG_URL


# PIL.ImageOps is used by the image composition helper.
from PIL import ImageOps
