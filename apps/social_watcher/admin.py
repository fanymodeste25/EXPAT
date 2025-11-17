from django.contrib import admin
from .models import SocialSource, SocialPost, WatcherLog


@admin.register(SocialSource)
class SocialSourceAdmin(admin.ModelAdmin):
    list_display = ['platform', 'account_name', 'recruiter', 'status',
                   'total_posts_found', 'total_jobs_imported', 'last_checked_at']
    list_filter = ['platform', 'status', 'last_checked_at']
    search_fields = ['account_name', 'account_url', 'recruiter__company_name']
    readonly_fields = ['total_posts_found', 'total_jobs_imported', 'last_checked_at', 'last_error']
    ordering = ['-created_at']


@admin.register(SocialPost)
class SocialPostAdmin(admin.ModelAdmin):
    list_display = ['platform', 'post_id', 'status', 'is_job_posting',
                   'confidence_score', 'post_date', 'detected_at']
    list_filter = ['platform', 'status', 'is_job_posting', 'post_date']
    search_fields = ['post_id', 'post_text', 'post_url']
    readonly_fields = ['platform', 'post_id', 'post_url', 'post_text',
                      'confidence_score', 'extracted_data', 'detected_at']
    ordering = ['-post_date']


@admin.register(WatcherLog)
class WatcherLogAdmin(admin.ModelAdmin):
    list_display = ['level', 'message', 'source', 'timestamp']
    list_filter = ['level', 'timestamp']
    search_fields = ['message', 'details']
    readonly_fields = ['source', 'level', 'message', 'details', 'timestamp']
    ordering = ['-timestamp']
