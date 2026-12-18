from dj_rest_auth.serializers import LoginSerializer as DJAuthLoginSerializer
from rest_framework import serializers


class LoginSerializer(DJAuthLoginSerializer):
    email = serializers.EmailField(required=True, allow_blank=False)
    username = None
