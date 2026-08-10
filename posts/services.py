import logging
from telethon import TelegramClient
from decouple import config
from django.db import transaction
from asgiref.sync import sync_to_async
from .models import TelegramPost

logger = logging.getLogger(__name__)

API_ID = config("TELEGRAM_API_ID", cast=int)
API_HASH = config("TELEGRAM_API_HASH")
CHANNEL_USERNAME = config("TELEGRAM_CHANNEL_USERNAME")

def _save_posts_bulk(posts_to_create):
    """
    Synchronous function to save posts in bulk to the database.
    This is used to wrap the asynchronous bulk_create method.
    """
    with transaction.atomic():
        TelegramPost.objects.bulk_create(posts_to_create, ignore_conflicts=True)

async def fetch_and_save_telegram_post(limit: int = 20) -> int:
    """
    Asynchronous fetching of posts from Telegram and bulk storage in the database
    """
    saved_count = 0

    async with TelegramClient("telegram_backend_session", API_ID, API_HASH) as client:
        messages = await client.get_messages(CHANNEL_USERNAME, limit=limit)
        posts_to_create = []

        for msg in messages:
            if not (msg.text or msg.media):
                continue

            exists = await TelegramPost.objects.filter(message_id=msg.id).aexists()
            if not exists:
                posts_to_create.append(
                    TelegramPost(
                        message_id=msg.id,
                        text=msg.text or "",
                        date_published=msg.date
                    )
                )

        if posts_to_create:
            await sync_to_async(_save_posts_bulk)(posts_to_create)
            saved_count = len(posts_to_create)
            logger.info(f"Successfully saved {saved_count} new telegram posts.")

    return saved_count