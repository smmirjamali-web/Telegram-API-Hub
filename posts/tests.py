from unittest.mock import patch, AsyncMock
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase
from .models import TelegramPost
from .services import fetch_and_save_telegram_post


class TelegramPostListViewTestCase(APITestCase):
    """
    Specific tests for the API View
    """
    def setUp(self):
        # Create some test data
        self.post1 = TelegramPost.objects.create(
            message_id=1001,
            text="First test post",
            date_published=timezone.now()
        )
        self.post2 = TelegramPost.objects.create(
            message_id=1002,
            text="Second test post",
            date_published=timezone.now()
        )
        self.url = reverse('post-list')  # Assuming you have a URL pattern named 'telegrampost-list'

    def test_get_post_list_success(self):
        """
        Test that the API returns a list of posts successfully.
        """
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Pagination (LimitOffsetPagination)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 2)

    def test_telegram_post_model_str_method(self):
        """
        Test the __str__ method of the TelegramPost model.
        """
        self.assertEqual(str(self.post1), "Post #1001")
        self.assertEqual(str(self.post2), "Post #1002")

class TelegramServiceTestCase(APITestCase):
    """
    Specific tests for the service function
    """
    @patch('posts.services.TelegramClient')
    def test_fetch_and_save_telegram_posts_mocked(self, mock_telegram_client):
        """
        Test that the service function fetches and saves posts correctly.
        """
        class MockTelegramMessage:
            def __init__(self, msg_id, text):
                self.id = msg_id
                self.text = text
                self.media = None
                self.date = timezone.now()

        # Mocking the Async Context Manager and the get_messages method.
        mock_client_instance = AsyncMock()
        mock_client_instance.get_messages.return_value = [
            MockTelegramMessage(2001, "Mocked post 1"),
            MockTelegramMessage(2002, "Mocked post 2")
        ]
        mock_telegram_client.return_value.__aenter__.return_value = mock_client_instance

        import asyncio
        saved_count = asyncio.run(fetch_and_save_telegram_post(limit=5))

        # Check the results
        self.assertEqual(saved_count, 2)
        self.assertTrue(TelegramPost.objects.filter(message_id=2001).exists())
        