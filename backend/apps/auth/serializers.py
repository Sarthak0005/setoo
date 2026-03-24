from rest_framework import serializers
from django.contrib.auth.models import User
from .models import FaceEncoding, AuthSession


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class FaceEncodingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaceEncoding
        fields = ['id', 'user', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class FaceRegistrationSerializer(serializers.Serializer):
    """Serializer for face registration with image data."""
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    image_data = serializers.CharField(help_text="Base64 encoded image or raw bytes")
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email already exists.")
        return value

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("User with this username already exists.")
        return value


class FaceAuthenticationSerializer(serializers.Serializer):
    """Serializer for face-based authentication."""
    image_data = serializers.CharField(help_text="Base64 encoded image")
    username = serializers.CharField(max_length=150, required=False)


class AuthSessionSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AuthSession
        fields = ['id', 'user', 'token', 'created_at', 'expires_at', 'is_active']
        read_only_fields = ['id', 'token', 'created_at', 'expires_at']
