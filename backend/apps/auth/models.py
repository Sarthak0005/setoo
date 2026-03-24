from django.db import models
from django.contrib.auth.models import User
import numpy as np


class FaceEncoding(models.Model):
    """Store face encodings for user authentication."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='face_encoding')
    encoding = models.BinaryField(help_text="Serialized numpy array of face embedding")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Face Encoding"
        verbose_name_plural = "Face Encodings"
        db_table = 'auth_face_encoding'

    def __str__(self):
        return f"Face Encoding for {self.user.username}"


class AuthSession(models.Model):
    """Track authentication sessions."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='auth_sessions')
    token = models.CharField(max_length=255, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Authentication Session"
        verbose_name_plural = "Authentication Sessions"
        db_table = 'auth_session'
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['user', 'is_active']),
        ]

    def __str__(self):
        return f"Session for {self.user.username}"
