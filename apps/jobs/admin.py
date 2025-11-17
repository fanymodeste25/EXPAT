from django.contrib import admin
from .models import Job, Application, SavedJob, JobView


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'recruiter', 'country', 'status', 'job_type',
                   'applications_count', 'views_count', 'published_at']
    list_filter = ['status', 'job_type', 'experience_level', 'country',
                  'relocation_support', 'visa_sponsorship', 'source', 'published_at']
    search_fields = ['title', 'recruiter__company_name', 'description', 'city']
    readonly_fields = ['views_count', 'applications_count', 'shortlisted_count', 'hired_count']
    ordering = ['-created_at']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'status', 'match_score', 'applied_at']
    list_filter = ['status', 'applied_at']
    search_fields = ['candidate__user__email', 'job__title']
    readonly_fields = ['match_score', 'match_details', 'applied_at']
    ordering = ['-applied_at']


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'created_at']
    list_filter = ['created_at']
    search_fields = ['candidate__user__email', 'job__title']
    ordering = ['-created_at']


@admin.register(JobView)
class JobViewAdmin(admin.ModelAdmin):
    list_display = ['job', 'candidate', 'ip_address', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['job__title', 'candidate__user__email', 'ip_address']
    readonly_fields = ['job', 'candidate', 'ip_address', 'user_agent', 'viewed_at']
    ordering = ['-viewed_at']
