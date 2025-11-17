from django.contrib import admin
from .models import Candidate, Experience, Education, CandidatePreference


class ExperienceInline(admin.TabularInline):
    model = Experience
    extra = 1


class EducationInline(admin.TabularInline):
    model = Education
    extra = 1


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'current_country', 'years_of_experience',
                   'is_actively_looking', 'profile_completeness', 'created_at']
    list_filter = ['is_actively_looking', 'is_visible_to_recruiters', 'current_country',
                  'availability', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'title']
    inlines = [ExperienceInline, EducationInline]
    ordering = ['-created_at']


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'title', 'company', 'start_date', 'end_date', 'is_current']
    list_filter = ['is_current', 'start_date']
    search_fields = ['candidate__user__email', 'company', 'title']


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'degree', 'institution', 'field_of_study', 'start_date', 'end_date']
    list_filter = ['degree', 'is_current']
    search_fields = ['candidate__user__email', 'institution', 'field_of_study']


@admin.register(CandidatePreference)
class CandidatePreferenceAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'email_notifications', 'notification_frequency', 'auto_apply']
    list_filter = ['email_notifications', 'notification_frequency', 'auto_apply']
