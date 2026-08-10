import asyncio
import logging
from celery import shared_task
from .services import fetch_and_save_telegram_post
from .bale_service import fetch_and_save_bale_posts

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 10},
    name="posts.tasks.fetch_telegram_posts_task"
)
def fetch_telegram_posts_task(self):
    """تسک اختصاصی برای دریافت پست‌های تلگرام"""
    try:
        count = asyncio.run(fetch_and_save_telegram_post(limit=20))
        logger.info(f"[Telegram Task] Successfully fetched {count} posts.")
        return f"Telegram: {count} posts"
    except Exception as exc:
        logger.error(f"[Telegram Task] Failed: {exc}")
        raise exc


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 10},
    name="posts.tasks.fetch_bale_posts_task"
)
def fetch_bale_posts_task(self):
    """تسک اختصاصی برای دریافت پست‌های بله"""
    try:
        count = asyncio.run(fetch_and_save_bale_posts())
        logger.info(f"[Bale Task] Successfully fetched {count} posts.")
        return f"Bale: {count} posts"
    except Exception as exc:
        logger.error(f"[Bale Task] Failed: {exc}")
        raise exc


@shared_task(name="posts.tasks.fetch_all_channel_posts_task")
def fetch_all_channel_posts_task():
    """
    تسک جامع برای اجرای همزمان دریافت از تلگرام و بله
    """
    # اجرا کردن هر دو تسک در صف Celery
    fetch_telegram_posts_task.delay()
    fetch_bale_posts_task.delay()
    return "Triggered both Telegram and Bale tasks."

@shared_task(name="posts.tasks.process_bale_webhook_post_task")
def process_bale_webhook_post_task(channel_post):
    """تسک Celery برای پردازش آنی پیام‌های دریافتی از Webhook"""
    from .bale_service import process_single_bale_message
    asyncio.run(process_single_bale_message(channel_post))