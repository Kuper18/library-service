from allauth.account.adapter import get_adapter
from dj_rest_auth.registration.serializers import (
    RegisterSerializer as DJRestAuthRegisterSerializer,
)
from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(DJRestAuthRegisterSerializer):
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    username = None

    def validate_email(self, email):
        email = super().validate_email(email)

        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                "User is already registered with this e-mail address."
            )

        return email

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        data.update(
            {
                "first_name": self.validated_data.get("first_name", ""),
                "last_name": self.validated_data.get("last_name", ""),
            }
        )
        return data

    def save(self, request):
        adapter = get_adapter()
        user = adapter.new_user(request)
        self.cleaned_data = self.get_cleaned_data()

        user = adapter.save_user(request, user, self, commit=False)
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.save()
        self.custom_signup(request, user)
        return user
