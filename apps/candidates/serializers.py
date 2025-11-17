"""
Serializers for candidates app
"""
from rest_framework import serializers
from .models import Candidate, Experience, Education, CandidatePreference
from apps.accounts.serializers import UserSerializer


class ExperienceSerializer(serializers.ModelSerializer):
    """Serializer for Experience"""

    class Meta:
        model = Experience
        fields = ['id', 'company', 'title', 'location', 'country', 'description',
                 'start_date', 'end_date', 'is_current', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class EducationSerializer(serializers.ModelSerializer):
    """Serializer for Education"""

    class Meta:
        model = Education
        fields = ['id', 'institution', 'degree', 'field_of_study', 'location', 'country',
                 'start_date', 'end_date', 'is_current', 'grade', 'description',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CandidatePreferenceSerializer(serializers.ModelSerializer):
    """Serializer for CandidatePreference"""

    class Meta:
        model = CandidatePreference
        fields = ['id', 'email_notifications', 'sms_notifications', 'push_notifications',
                 'notification_frequency', 'auto_apply', 'minimum_match_score',
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CandidateSerializer(serializers.ModelSerializer):
    """Serializer for Candidate with related data"""
    user = UserSerializer(read_only=True)
    experiences = ExperienceSerializer(many=True, read_only=True)
    education = EducationSerializer(many=True, read_only=True)
    preferences = CandidatePreferenceSerializer(read_only=True)

    class Meta:
        model = Candidate
        fields = [
            'id', 'user', 'date_of_birth', 'nationality', 'current_country', 'current_city',
            'title', 'bio', 'years_of_experience', 'cv_file', 'cover_letter', 'portfolio_url',
            'skills', 'languages', 'certifications', 'desired_countries', 'desired_roles',
            'desired_industries', 'min_salary_expectation', 'max_salary_expectation',
            'salary_currency', 'availability', 'relocation_status', 'has_passport',
            'visa_sponsorship_needed', 'is_actively_looking', 'is_visible_to_recruiters',
            'profile_completeness', 'experiences', 'education', 'preferences',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'profile_completeness', 'created_at', 'updated_at']


class CandidateCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating Candidate"""

    class Meta:
        model = Candidate
        fields = [
            'date_of_birth', 'nationality', 'current_country', 'current_city',
            'title', 'bio', 'years_of_experience', 'cv_file', 'cover_letter', 'portfolio_url',
            'skills', 'languages', 'certifications', 'desired_countries', 'desired_roles',
            'desired_industries', 'min_salary_expectation', 'max_salary_expectation',
            'salary_currency', 'availability', 'relocation_status', 'has_passport',
            'visa_sponsorship_needed', 'is_actively_looking', 'is_visible_to_recruiters'
        ]

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        instance.calculate_profile_completeness()
        return instance


class CandidateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for candidate lists"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = Candidate
        fields = ['id', 'user_email', 'user_name', 'title', 'current_country',
                 'years_of_experience', 'is_actively_looking', 'profile_completeness']
        read_only_fields = ['id']
