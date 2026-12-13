from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from habits.validators import validate_habit_data


class Habit(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Создатель привычки",
    )
    place = models.CharField(
        max_length=255,
        verbose_name="Место выполнения",
    )
    time = models.TimeField(
        verbose_name="Время выполнения",
    )
    action = models.CharField(
        max_length=255,
        verbose_name="Действие",
    )
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Признак приятной привычки",
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Периодичность в днях",
    )
    reward = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name="Вознаграждение",
    )
    duration = models.PositiveSmallIntegerField(
        verbose_name="Время на выполнение в секундах",
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name="Признак публичности",
    )

    def clean(self):
        super().clean()
        try:
            validate_habit_data(self)
        except ValueError as e:
            raise ValidationError(str(e))

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ("id",)

    def __str__(self):
        return f"Я буду {self.action} в {self.time} (место: {self.place})"
