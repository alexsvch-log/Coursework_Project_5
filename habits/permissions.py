from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Разрешает доступ только создателю (владельцу) объекта."""

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user
