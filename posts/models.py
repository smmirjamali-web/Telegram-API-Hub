from django.db import models


class TelegramPost(models.Model):
    message_id = models.BigIntegerField(unique=True, db_index=True)
    text = models.TextField(blank=True, null=True)
    media_url = models.URLField(max_length=500, blank=True, null=True)
    date_published = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date_published"]
        indexes = [models.Index(fields=["-date_published", "message_id"]),]

    def __str__(self):
        return f"Post #{self.message_id}"
