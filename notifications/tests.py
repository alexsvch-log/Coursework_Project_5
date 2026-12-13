from datetime import datetime
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone

from habits.models import Habit
from notifications.services import (
    send_notification,
    send_telegram_message,
    send_vk_message,
)
from notifications.tasks import send_habit_reminders
from users.models import User


class NotificationTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="notify@example.com",
            password="StrongPassword123",
            chat_id="563956961",
        )
        self.habit = Habit.objects.create(
            owner=self.user,
            place="парк",
            time="09:00:00",
            action="утренняя пробежка",
            reward="кофе",
            periodicity=1,
            duration=60,
            is_pleasant=False,
        )

    @override_settings(VK_API_TOKEN="test_vk_token", TELEGRAM_BOT_TOKEN="")
    @patch("notifications.services.requests.post")
    def test_send_vk_notification(self, mock_post):
        """Тест отправки сообщения через VK API."""
        send_notification("563956961", "Тестовое напоминание")
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertIn("messages.send", args[0])
        self.assertEqual(kwargs["params"]["user_id"], "563956961")

    @override_settings(VK_API_TOKEN="", TELEGRAM_BOT_TOKEN="test_tg_token")
    @patch("notifications.services.requests.post")
    def test_send_telegram_notification(self, mock_post):
        """Тест резервной отправки сообщения через Telegram Bot API."""
        send_notification("123456", "Тест ТГ")
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertIn("sendMessage", args[0])
        self.assertEqual(kwargs["params"]["chat_id"], "123456")

    @override_settings(VK_API_TOKEN="", TELEGRAM_BOT_TOKEN="")
    @patch("notifications.services.requests.post")
    def test_send_without_tokens_does_not_call_api(self, mock_post):
        """Тест отсутствия запросов при пустых токенах."""
        send_vk_message("123", "Тест")
        send_telegram_message("123", "Тест")
        mock_post.assert_not_called()

    @patch("notifications.tasks.send_notification")
    @patch("notifications.tasks.timezone.localtime")
    def test_send_habit_reminders_task(self, mock_localtime, mock_send):
        """Тест периодической задачи Celery Beat на отправку напоминания."""
        fixed_now = timezone.make_aware(datetime(2026, 12, 12, 9, 0, 0))
        mock_localtime.return_value = fixed_now

        send_habit_reminders()
        mock_send.assert_called_once()
        chat_id, text = mock_send.call_args[0]
        self.assertEqual(chat_id, "563956961")
        self.assertIn("утренняя пробежка", text)
        self.assertIn("кофе", text)
