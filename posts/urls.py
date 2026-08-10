from django.urls import path

from .views import BaleWebhookView, PostListAPIView

urlpatterns = [
    path("posts/", PostListAPIView.as_view(), name="post-list"),
    path("bale/webhook/", BaleWebhookView.as_view(), name="bale-webhook"),
]
