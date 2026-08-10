from rest_framework import serializers
from .models import TelegramPost


class TelegramPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramPost
        fields = ["id", "message_id", "text", "media_url", "date_published"]
        read_only_fields = fields