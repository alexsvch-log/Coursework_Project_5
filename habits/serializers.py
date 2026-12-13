from rest_framework import serializers
from habits.models import Habit
from habits.validators import validate_habit_data


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("owner",)

    def validate(self, attrs):
        # При обновлении (PUT/PATCH) объединяем старые поля объекта с новыми данными
        data = {}
        if self.instance:
            data = {
                "reward": self.instance.reward,
                "related_habit": self.instance.related_habit,
                "duration": self.instance.duration,
                "is_pleasant": self.instance.is_pleasant,
                "periodicity": self.instance.periodicity,
            }
        data.update(attrs)
        try:
            validate_habit_data(data)
        except ValueError as e:
            raise serializers.ValidationError(str(e))
        return attrs
