
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, LoginAttempt

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'role', 'is_email_verified', 'is_active', 'created_at')
    list_filter = ('role', 'is_email_verified', 'is_active', 'role', 'is_superuser')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('-created_at',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Custom Fields', {
            'fields': ('role', 'is_email_verified', 'email_verification_token', 'password_reset_token', 'password_reset_token_expires')
            }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        'Custom Fields', {
            'fields': ('role', 'email')
            }
        )
    

@admin.register(LoginAttempt)
class LoginAttemptsAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'attempted_at', 'successful')
    list_filter = ('successful', 'attempted_at')
    search_fields = ('email', 'ip_address')
    readonly_fields = ('email', 'attempted_at', 'ip_address', 'successful')
    ordering = ('-attempted_at',)