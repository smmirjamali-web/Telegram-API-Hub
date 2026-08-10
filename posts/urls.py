from django.urls import path

from .views import BaleWebhookView, ListAPIView

urlpatterns = [
    path("posts/", ListAPIView.as_view(), name="post-list"),
    path("bale/webhook/", BaleWebhookView.as_view(), name="bale-webhook"),
]
