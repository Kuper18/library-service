from allauth.account.models import EmailAddress
from rest_framework.permissions import SAFE_METHODS, BasePermission


def is_verified(user) -> bool:
    return EmailAddress.objects.filter(
        user=user,
        verified=True,
    ).exists()


class IsVerified(BasePermission):
    message = "Email address is not verified."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False

        return is_verified(user)


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
            and is_verified(request.user)
        )
