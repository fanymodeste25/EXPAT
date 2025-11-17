from django.contrib import admin
from .models import JobMatch, MatchingWeight


@admin.register(JobMatch)
class JobMatchAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'overall_score', 'status', 'notification_sent', 'matched_at']
    list_filter = ['status', 'notification_sent', 'matched_at']
    search_fields = ['candidate__user__email', 'job__title']
    readonly_fields = ['overall_score', 'skills_score', 'experience_score',
                      'location_score', 'salary_score', 'match_explanation', 'matched_at']
    ordering = ['-overall_score', '-matched_at']


@admin.register(MatchingWeight)
class MatchingWeightAdmin(admin.ModelAdmin):
    list_display = ['name', 'skills_weight', 'experience_weight', 'location_weight',
                   'salary_weight', 'education_weight', 'is_active']
    list_filter = ['is_active']
    ordering = ['-is_active', '-created_at']
