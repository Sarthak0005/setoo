from django.contrib import admin
from .models import FaceEncoding, AuthSession


@admin.register(FaceEncoding)
class FaceEncodingAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'updated_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AuthSession)
class AuthSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'expires_at', 'is_active')
    list_filter = ('created_at', 'is_active')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('created_at', 'token')
