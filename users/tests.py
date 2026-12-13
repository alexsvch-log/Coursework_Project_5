from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class UserAuthTestCase(APITestCase):
    def setUp(self):
        self.register_url = reverse("users:register")
        self.login_url = reverse("users:login")
        self.user_data = {
            "email": "student@example.com",
            "password": "StrongPassword123",
            "chat_id": "123456789",
        }

    def test_user_registration(self):
        """Тест успешной регистрации пользователя."""
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(User.objects.first().email, "student@example.com")

    def test_user_login_jwt(self):
        """Тест получения JWT-токенов при входе."""
        User.objects.create_user(
            email=self.user_data["email"],
            password=self.user_data["password"],
        )
        response = self.client.post(
            self.login_url,
            {
                "email": self.user_data["email"],
                "password": self.user_data["password"],
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_create_superuser_and_str(self):
        """Тест создания суперпользователя и строкового представления."""
        admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminPassword123",
        )
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)
        self.assertEqual(str(admin), "admin@example.com")
