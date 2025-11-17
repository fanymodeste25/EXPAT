"""
Serializers for recruiters app
"""
from rest_framework import serializers
from .models import Recruiter, RecruiterReview
from apps.accounts.serializers import UserSerializer


class RecruiterSerializer(serializers.ModelSerializer):
    """Serializer for Recruiter with related data"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = Recruiter
        fields = [
            'id', 'user', 'company_name', 'company_website', 'company_logo', 'company_description',
            'company_size', 'industry', 'headquarters_country', 'headquarters_city',
            'operating_countries', 'contact_person', 'contact_position', 'contact_phone',
            'is_verified', 'verified_at', 'subscription_plan', 'subscription_start_date',
            'subscription_end_date', 'monthly_job_posts_limit', 'monthly_job_posts_used',
            'monthly_candidate_contacts_limit', 'monthly_candidate_contacts_used',
            'total_jobs_posted', 'total_hires', 'linkedin_company_url', 'twitter_url',
            'facebook_url', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'is_verified', 'verified_at', 'subscription_plan', 'subscription_start_date',
            'subscription_end_date', 'monthly_job_posts_used', 'monthly_candidate_contacts_used',
            'total_jobs_posted', 'total_hires', 'total_commission_paid', 'created_at', 'updated_at'
        ]


class RecruiterCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating Recruiter"""

    class Meta:
        model = Recruiter
        fields = [
            'company_name', 'company_website', 'company_logo', 'company_description',
            'company_size', 'industry', 'headquarters_country', 'headquarters_city',
            'operating_countries', 'contact_person', 'contact_position', 'contact_phone',
            'linkedin_company_url', 'twitter_url', 'facebook_url'
        ]


class RecruiterListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for recruiter lists"""

    class Meta:
        model = Recruiter
        fields = ['id', 'company_name', 'industry', 'headquarters_country', 'is_verified',
                 'subscription_plan', 'total_jobs_posted']
        read_only_fields = ['id']


class RecruiterReviewSerializer(serializers.ModelSerializer):
    """Serializer for RecruiterReview"""
    candidate_name = serializers.CharField(source='candidate.user.full_name', read_only=True)

    class Meta:
        model = RecruiterReview
        fields = ['id', 'recruiter', 'candidate', 'candidate_name', 'rating', 'title',
                 'comment', 'is_verified_hire', 'created_at', 'updated_at']
        read_only_fields = ['id', 'is_verified_hire', 'created_at', 'updated_at']
