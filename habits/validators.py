def validate_habit_data(data):
    """Проверка бизнес-правил для привычки (независимая от фреймворков)."""

    if isinstance(data, dict):
        reward = data.get("reward")
        related_habit = data.get("related_habit")
        duration = data.get("duration")
        is_pleasant = data.get("is_pleasant", False)
        periodicity = data.get("periodicity", 1)
    else:
        reward = data.reward
        related_habit = data.related_habit
        duration = data.duration
        is_pleasant = data.is_pleasant
        periodicity = data.periodicity

    # 1. Исключить одновременный выбор связанной привычки и вознаграждения
    if reward and related_habit:
        raise ValueError("Нельзя одновременно выбрать связанную привычку и указать вознаграждение.")

    # 2. Время выполнения должно быть не больше 120 секунд
    if duration is not None and duration > 120:
        raise ValueError("Время выполнения привычки не должно превышать 120 секунд.")

    # 3. В связанные привычки могут попадать только приятные привычки
    if related_habit and not related_habit.is_pleasant:
        raise ValueError("В связанные привычки можно добавлять только привычки с признаком приятной.")

    # 4. У приятной привычки не может быть вознаграждения или связанной привычки
    if is_pleasant and (reward or related_habit):
        raise ValueError("У приятной привычки не может быть вознаграждения или связанной привычки.")

    # 5. Нельзя выполнять привычку реже, чем 1 раз в 7 дней (и реже 1 дня)
    if periodicity is not None and (periodicity < 1 or periodicity > 7):
        raise ValueError("Периодичность выполнения должна быть от 1 до 7 дней.")
