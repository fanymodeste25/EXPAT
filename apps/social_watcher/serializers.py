"""
Serializers for social_watcher app
"""
from rest_framework import serializers
from .models import SocialSource, SocialPost, WatcherLog


class SocialSourceSerializer(serializers.ModelSerializer):
    """Serializer for SocialSource"""
    recruiter_company = serializers.CharField(source='recruiter.company_name', read_only=True)

    class Meta:
        model = SocialSource
        fields = [
            'id', 'recruiter', 'recruiter_company', 'platform', 'account_url', 'account_id',
            'account_name', 'keywords', 'status', 'check_frequency', 'last_checked_at',
            'last_post_id', 'total_posts_found', 'total_jobs_imported', 'last_error',
            'error_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'last_checked_at', 'last_post_id', 'total_posts_found',
                           'total_jobs_imported', 'last_error', 'error_count',
                           'created_at', 'updated_at']


class SocialSourceCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating SocialSource"""

    class Meta:
        model = SocialSource
        fields = ['platform', 'account_url', 'account_id', 'account_name', 'keywords',
                 'status', 'check_frequency', 'auth_token', 'refresh_token']
        extra_kwargs = {
            'auth_token': {'write_only': True},
            'refresh_token': {'write_only': True}
        }


class SocialPostSerializer(serializers.ModelSerializer):
    """Serializer for SocialPost"""
    source_platform = serializers.CharField(source='source.platform', read_only=True)

    class Meta:
        model = SocialPost
        fields = [
            'id', 'source', 'source_platform', 'platform', 'post_id', 'post_url', 'post_text',
            'post_date', 'media_urls', 'is_job_posting', 'confidence_score', 'extracted_data',
            'status', 'imported_job', 'detected_at', 'reviewed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'platform', 'post_id', 'post_url', 'post_text', 'post_date',
                           'media_urls', 'is_job_posting', 'confidence_score', 'extracted_data',
                           'detected_at', 'created_at', 'updated_at']


class SocialPostUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating SocialPost status"""

    class Meta:
        model = SocialPost
        fields = ['status', 'imported_job']


class WatcherLogSerializer(serializers.ModelSerializer):
    """Serializer for WatcherLog"""

    class Meta:
        model = WatcherLog
        fields = ['id', 'source', 'level', 'message', 'details', 'timestamp']
        read_only_fields = ['id', 'timestamp']
