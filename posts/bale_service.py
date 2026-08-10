import logging
import httpx
from decouple import config
from asgiref.sync import sync_to_async
from django.db import transaction
from .models import TelegramPost

logger = logging.getLogger(__name__)

BALE_BOT_TOKEN = config("BALE_BOT_TOKEN")
BALE_API_URL = f"https://tapi.bale.ai/bot{BALE_BOT_TOKEN}"


def _save_posts_bulk(posts_to_create):
    """ذخیره اتمیک در دیتابیس"""
    with transaction.atomic():
        TelegramPost.objects.bulk_create(posts_to_create, ignore_conflicts=True)


async def _get_bale_file_url(client: httpx.AsyncClient, file_id: str) -> str | None:
    """دریافت لینک مستقیم دانلود فایل از سرور بله"""
    try:
        res = await client.get(f"{BALE_API_URL}/getFile", params={"file_id": file_id})
        if res.status_code == 200:
            data = res.json()
            if data.get("ok"):
                file_path = data["result"].get("file_path")
                if file_path:
                    return f"https://tapi.bale.ai/file/bot{BALE_BOT_TOKEN}/{file_path}"
    except Exception as e:
        logger.error(f"Error fetching Bale file path: {e}")
    return None


async def process_single_bale_message(channel_post: dict) -> bool:
    """پردازش یک پیام بله (مناسب برای وب‌هوک و تسک‌های آنی)"""
    msg_id = channel_post.get("message_id")
    if not msg_id:
        return False

    exists = await TelegramPost.objects.filter(message_id=msg_id).aexists()
    if exists:
        return False

    text = channel_post.get("text") or channel_post.get("caption") or ""
    file_id = None

    # شناسایی تمامی انواع رسانه
    if "photo" in channel_post and channel_post["photo"]:
        file_id = channel_post["photo"][-1].get("file_id")
        text = text or "📷 [تصویر]"
    elif "video" in channel_post:
        file_id = channel_post["video"].get("file_id")
        text = text or "🎥 [ویدیو]"
    elif "document" in channel_post:
        file_id = channel_post["document"].get("file_id")
        text = text or "📁 [فایل/سند]"
    elif "audio" in channel_post or "voice" in channel_post:
        media_obj = channel_post.get("audio") or channel_post.get("voice")
        file_id = media_obj.get("file_id") if media_obj else None
        text = text or "🎙️ [صدا/پادکست]"
    elif "sticker" in channel_post:
        file_id = channel_post["sticker"].get("file_id")
        text = text or "🎨 [استیکر]"

    media_url = None
    async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
        if file_id:
            media_url = await _get_bale_file_url(client, file_id)

    date_unix = channel_post.get("date")
    from datetime import datetime, timezone
    date_published = datetime.fromtimestamp(date_unix, tz=timezone.utc) if date_unix else datetime.now(timezone.utc)

    if text or media_url:
        await TelegramPost.objects.acreate(
            message_id=msg_id,
            text=text,
            media_url=media_url,
            date_published=date_published
        )
        return True
    return False


async def fetch_and_save_bale_posts() -> int:
    """دریافت دسته‌ای پیام‌ها از طریق Polling"""
    saved_count = 0
    url = f"{BALE_API_URL}/getUpdates"

    async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
        try:
            response = await client.get(url)
            if response.status_code != 200:
                return 0

            data = response.json()
            if not data.get("ok"):
                return 0

            for update in data.get("result", []):
                channel_post = update.get("channel_post") or update.get("message")
                if channel_post:
                    saved = await process_single_bale_message(channel_post)
                    if saved:
                        saved_count += 1

        except Exception as e:
            logger.error(f"Error fetching from Bale: {e}")

    return saved_count