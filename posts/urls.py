from django.urls import path

from .views import BaleWebhookView, TelegramPostListView

urlpatterns = [
    path("posts/", TelegramPostListView.as_view(), name="post-list"),
    path("bale/webhook/", BaleWebhookView.as_view(), name="bale-webhook"),
]
