
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsManagerOrOwner(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.user.role == 'manager':
            return True

        if request.method in SAFE_METHODS:
            return obj.author == request.user

        return obj.author == request.user and obj.status == 'new'

