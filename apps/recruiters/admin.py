from django.contrib import admin
from .models import Recruiter, RecruiterReview


@admin.register(Recruiter)
class RecruiterAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'user', 'is_verified', 'subscription_plan',
                   'total_jobs_posted', 'total_hires', 'created_at']
    list_filter = ['is_verified', 'subscription_plan', 'industry', 'created_at']
    search_fields = ['company_name', 'user__email', 'contact_person']
    readonly_fields = ['total_jobs_posted', 'total_hires', 'total_commission_paid']
    ordering = ['-created_at']


@admin.register(RecruiterReview)
class RecruiterReviewAdmin(admin.ModelAdmin):
    list_display = ['recruiter', 'candidate', 'rating', 'is_verified_hire', 'created_at']
    list_filter = ['rating', 'is_verified_hire', 'created_at']
    search_fields = ['recruiter__company_name', 'candidate__user__email']
    ordering = ['-created_at']
