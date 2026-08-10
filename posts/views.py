from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import TelegramPost
from .serializers import TelegramPostSerializer
from .tasks import process_bale_webhook_post_task


class TelegramPostListView(ListAPIView):
    """
    Read-only API optimized with queryset defer/only
    """

    queryset = TelegramPost.objects.all().only(
        "id", "message_id", "text", "media_url", "date_published"
    )
    serializer_class = TelegramPostSerializer
    permission_classes = [AllowAny]


class BaleWebhookView(APIView):
    """دریافت آلارم/پست جدید لحظه‌ای از سمت بله"""

    def post(self, request, *args, **kwargs):
        data = request.data
        channel_post = data.get("channel_post") or data.get("message")

        if channel_post:
            # ارسال پیام به تسک Celery جهت پردازش فوری
            process_bale_webhook_post_task.delay(channel_post)

        return Response({"status": "ok"}, status=status.HTTP_200_OK)
