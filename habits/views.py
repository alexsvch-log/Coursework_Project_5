from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from habits.models import Habit
from habits.paginators import HabitPaginator
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


class HabitListCreateAPIView(generics.ListCreateAPIView):
    """Список привычек текущего пользователя и создание новой привычки."""

    serializer_class = HabitSerializer
    pagination_class = HabitPaginator
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Habit.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class HabitRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Просмотр, обновление и удаление привычки владельцем."""

    queryset = Habit.objects.all()
    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated, IsOwner)


class PublicHabitListAPIView(generics.ListAPIView):
    """Список всех публичных привычек (только для чтения)."""

    serializer_class = HabitSerializer
    pagination_class = HabitPaginator
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)
