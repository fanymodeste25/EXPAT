"""
Serializers for jobs app
"""
from rest_framework import serializers
from .models import Job, Application, SavedJob
from apps.recruiters.serializers import RecruiterListSerializer
from apps.candidates.serializers import CandidateListSerializer


class JobSerializer(serializers.ModelSerializer):
    """Serializer for Job with full details"""
    recruiter = RecruiterListSerializer(read_only=True)

    class Meta:
        model = Job
        fields = [
            'id', 'recruiter', 'title', 'description', 'requirements', 'responsibilities',
            'benefits', 'job_type', 'experience_level', 'industry', 'category', 'location_type',
            'country', 'city', 'address', 'salary_min', 'salary_max', 'salary_currency',
            'salary_period', 'show_salary', 'required_skills', 'preferred_skills',
            'required_languages', 'education_level', 'years_of_experience', 'relocation_support',
            'visa_sponsorship', 'relocation_package_details', 'commission_type', 'commission_amount',
            'commission_percentage', 'status', 'published_at', 'expires_at', 'application_deadline',
            'source', 'source_url', 'views_count', 'applications_count', 'slug',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'views_count', 'applications_count', 'created_at', 'updated_at']


class JobCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating Job"""

    class Meta:
        model = Job
        fields = [
            'title', 'description', 'requirements', 'responsibilities', 'benefits', 'job_type',
            'experience_level', 'industry', 'category', 'location_type', 'country', 'city',
            'address', 'salary_min', 'salary_max', 'salary_currency', 'salary_period',
            'show_salary', 'required_skills', 'preferred_skills', 'required_languages',
            'education_level', 'years_of_experience', 'relocation_support', 'visa_sponsorship',
            'relocation_package_details', 'commission_type', 'commission_amount',
            'commission_percentage', 'status', 'expires_at', 'application_deadline'
        ]


class JobListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for job lists"""
    company_name = serializers.CharField(source='recruiter.company_name', read_only=True)
    company_logo = serializers.ImageField(source='recruiter.company_logo', read_only=True)

    class Meta:
        model = Job
        fields = ['id', 'title', 'company_name', 'company_logo', 'country', 'city', 'job_type',
                 'experience_level', 'salary_min', 'salary_max', 'salary_currency',
                 'relocation_support', 'visa_sponsorship', 'status', 'published_at']
        read_only_fields = ['id']


class ApplicationSerializer(serializers.ModelSerializer):
    """Serializer for Application with full details"""
    job = JobListSerializer(read_only=True)
    candidate = CandidateListSerializer(read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'job', 'candidate', 'cover_letter', 'cv_file', 'additional_documents',
            'status', 'status_history', 'match_score', 'match_details', 'recruiter_notes',
            'applied_at', 'reviewed_at', 'hired_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'match_score', 'match_details', 'applied_at',
                           'reviewed_at', 'hired_at', 'created_at', 'updated_at']


class ApplicationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Application"""

    class Meta:
        model = Application
        fields = ['job', 'cover_letter', 'cv_file', 'additional_documents']


class ApplicationUpdateStatusSerializer(serializers.ModelSerializer):
    """Serializer for updating application status (recruiter only)"""

    class Meta:
        model = Application
        fields = ['status', 'recruiter_notes']


class SavedJobSerializer(serializers.ModelSerializer):
    """Serializer for SavedJob"""
    job = JobListSerializer(read_only=True)

    class Meta:
        model = SavedJob
        fields = ['id', 'job', 'notes', 'created_at']
        read_only_fields = ['id', 'created_at']
