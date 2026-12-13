from django.urls import path

from habits.apps import HabitsConfig
from habits.views import (
    HabitListCreateAPIView,
    HabitRetrieveUpdateDestroyAPIView,
    PublicHabitListAPIView,
)

app_name = HabitsConfig.name

urlpatterns = [
    path("", HabitListCreateAPIView.as_view(), name="habit_list_create"),
    path("public/", PublicHabitListAPIView.as_view(), name="public_habit_list"),
    path(
        "<int:pk>/",
        HabitRetrieveUpdateDestroyAPIView.as_view(),
        name="habit_detail",
    ),
]
