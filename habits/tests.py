from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from users.models import User


class HabitTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="owner@example.com", password="StrongPassword123"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com", password="StrongPassword123"
        )
        self.client.force_authenticate(user=self.user)

        self.list_create_url = reverse("habits:habit_list_create")
        self.public_list_url = reverse("habits:public_habit_list")

        self.pleasant_habit = Habit.objects.create(
            owner=self.user,
            place="кухня",
            time="08:30:00",
            action="выпить кофе",
            is_pleasant=True,
            duration=60,
            is_public=False,
        )
        self.habit = Habit.objects.create(
            owner=self.user,
            place="парк",
            time="08:00:00",
            action="пробежка",
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            periodicity=1,
            duration=120,
            is_public=True,
        )

    def test_create_habit_success(self):
        """Тест успешного создания полезной привычки с вознаграждением."""
        data = {
            "place": "дом",
            "time": "19:00:00",
            "action": "чтение книги",
            "reward": "шоколадка",
            "duration": 90,
            "periodicity": 2,
            "is_public": True,
        }
        response = self.client.post(self.list_create_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)
        self.assertEqual(response.data["owner"], self.user.id)

    def test_habit_validators(self):
        """Тест всех бизнес-валидаторов привычки."""
        base = {
            "place": "дом",
            "time": "10:00:00",
            "action": "тест",
            "duration": 60,
            "periodicity": 1,
        }

        # 1. Одновременно вознаграждение и связанная привычка
        res1 = self.client.post(
            self.list_create_url,
            {**base, "reward": "торт", "related_habit": self.pleasant_habit.id},
        )
        self.assertEqual(res1.status_code, status.HTTP_400_BAD_REQUEST)

        # 2. Время выполнения больше 120 секунд
        res2 = self.client.post(
            self.list_create_url, {**base, "duration": 121}
        )
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)

        # 3. В связанные привычки добавлена не приятная привычка
        res3 = self.client.post(
            self.list_create_url, {**base, "related_habit": self.habit.id}
        )
        self.assertEqual(res3.status_code, status.HTTP_400_BAD_REQUEST)

        # 4. У приятной привычки указано вознаграждение
        res4 = self.client.post(
            self.list_create_url,
            {**base, "is_pleasant": True, "reward": "чай"},
        )
        self.assertEqual(res4.status_code, status.HTTP_400_BAD_REQUEST)

        # 5. Периодичность больше 7 дней или меньше 1
        res5 = self.client.post(
            self.list_create_url, {**base, "periodicity": 8}
        )
        self.assertEqual(res5.status_code, status.HTTP_400_BAD_REQUEST)

    def test_habit_retrieve_update_delete_owner(self):
        """Тест просмотра, обновления и удаления привычки владельцем."""
        detail_url = reverse("habits:habit_detail", args=[self.habit.id])

        # Просмотр
        res_get = self.client.get(detail_url)
        self.assertEqual(res_get.status_code, status.HTTP_200_OK)
        self.assertIn("пробежка", str(self.habit))

        # Частичное обновление (PATCH)
        res_patch = self.client.patch(detail_url, {"place": "стадион"})
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(res_patch.data["place"], "стадион")

        # Удаление
        res_del = self.client.delete(detail_url)
        self.assertEqual(res_del.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 1)

    def test_other_user_cannot_access_habit(self):
        """Тест запрета доступа к чужой привычке."""
        self.client.force_authenticate(user=self.other_user)
        detail_url = reverse("habits:habit_detail", args=[self.habit.id])

        res_get = self.client.get(detail_url)
        self.assertEqual(res_get.status_code, status.HTTP_403_FORBIDDEN)

        res_patch = self.client.patch(detail_url, {"place": "чужое место"})
        self.assertEqual(res_patch.status_code, status.HTTP_403_FORBIDDEN)

    def test_public_habits_and_pagination(self):
        """Тест списка публичных привычек и пагинации по 5 элементов."""
        for i in range(6):
            Habit.objects.create(
                owner=self.other_user,
                place="офис",
                time="12:00:00",
                action=f"привычка {i}",
                duration=30,
                is_public=True,
            )

        response = self.client.get(self.public_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 7)
        self.assertEqual(len(response.data["results"]), 5)
