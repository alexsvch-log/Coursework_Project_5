from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from notifications.services import send_notification


@shared_task
def send_habit_reminders():
    """Проверяет привычки на текущую минуту и отправляет уведомления."""
    now = timezone.localtime()
    current_time = now.time().replace(second=0, microsecond=0)

    # Берем только полезные привычки (is_pleasant=False), у владельцев которых указан chat_id
    habits = Habit.objects.filter(
        is_pleasant=False,
        time__hour=current_time.hour,
        time__minute=current_time.minute,
        owner__chat_id__isnull=False,
    ).exclude(owner__chat_id="")

    for habit in habits:
        # Проверка периодичности: считаем номер дня от начала эпохи (1970-01-01)
        days_since_epoch = (now.date() - timezone.datetime(1970, 1, 1).date()).days
        if days_since_epoch % habit.periodicity != 0:
            continue

        message = (
            f"Напоминание о привычке!\n"
            f"Я буду {habit.action} в {habit.time.strftime('%H:%M')} (место: {habit.place})."
        )
        if habit.reward:
            message += f"\nВознаграждение: {habit.reward}"
        elif habit.related_habit:
            message += f"\nПриятная привычка после: {habit.related_habit.action}"

        send_notification(habit.owner.chat_id, message)
