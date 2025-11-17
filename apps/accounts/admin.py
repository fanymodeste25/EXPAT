from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'user_type', 'is_email_verified', 'is_active', 'created_at']
    list_filter = ['user_type', 'is_email_verified', 'is_active', 'created_at']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-created_at']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('user_type', 'phone', 'profile_picture', 'is_email_verified',
                      'is_profile_complete', 'linkedin_id')
        }),
        ('GDPR Compliance', {
            'fields': ('consent_data_processing', 'consent_marketing', 'consent_date',
                      'data_retention_date')
        }),
    )


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'resource_type', 'timestamp', 'ip_address']
    list_filter = ['action', 'timestamp']
    search_fields = ['user__email', 'resource_type', 'ip_address']
    readonly_fields = ['user', 'action', 'resource_type', 'resource_id', 'ip_address',
                      'user_agent', 'details', 'timestamp']
    ordering = ['-timestamp']
