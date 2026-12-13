import random
import requests
from django.conf import settings


def send_vk_message(chat_id: str, message: str) -> None:
    """Отправляет сообщение пользователю через VK API."""
    if not settings.VK_API_TOKEN or not chat_id:
        return

    url = "https://api.vk.com/method/messages.send"
    params = {
        "user_id": chat_id,
        "message": message,
        "random_id": random.randint(1, 2_147_483_647),
        "access_token": settings.VK_API_TOKEN,
        "v": "5.199",
    }
    requests.post(url, params=params, timeout=10)
    # response = requests.post(url, params=params, timeout=10)
    # print("VK API response:", response.json())


def send_telegram_message(chat_id: str, message: str) -> None:
    """Резервная отправка сообщения через Telegram Bot API."""
    if not settings.TELEGRAM_BOT_TOKEN or not chat_id:
        return

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": chat_id,
        "text": message,
    }
    requests.post(url, params=params, timeout=10)


def send_notification(chat_id: str, message: str) -> None:
    """Отправляет уведомление в доступный мессенджер."""
    if settings.VK_API_TOKEN:
        send_vk_message(chat_id, message)
    elif settings.TELEGRAM_BOT_TOKEN:
        send_telegram_message(chat_id, message)
