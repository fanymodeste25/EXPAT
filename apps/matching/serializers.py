"""
Serializers for matching app
"""
from rest_framework import serializers
from .models import JobMatch, MatchingWeight
from apps.jobs.serializers import JobListSerializer
from apps.candidates.serializers import CandidateListSerializer


class JobMatchSerializer(serializers.ModelSerializer):
    """Serializer for JobMatch with full details"""
    job = JobListSerializer(read_only=True)
    candidate = CandidateListSerializer(read_only=True)

    class Meta:
        model = JobMatch
        fields = [
            'id', 'candidate', 'job', 'overall_score', 'skills_score', 'experience_score',
            'location_score', 'salary_score', 'education_score', 'match_explanation',
            'missing_skills', 'matching_skills', 'status', 'notification_sent',
            'notification_sent_at', 'matched_at', 'viewed_at', 'responded_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'overall_score', 'skills_score', 'experience_score', 'location_score',
            'salary_score', 'education_score', 'match_explanation', 'missing_skills',
            'matching_skills', 'notification_sent', 'notification_sent_at', 'matched_at',
            'created_at', 'updated_at'
        ]


class JobMatchUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating JobMatch status"""

    class Meta:
        model = JobMatch
        fields = ['status', 'viewed_at', 'responded_at']


class MatchingWeightSerializer(serializers.ModelSerializer):
    """Serializer for MatchingWeight"""

    class Meta:
        model = MatchingWeight
        fields = [
            'id', 'name', 'description', 'skills_weight', 'experience_weight',
            'location_weight', 'salary_weight', 'education_weight', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        """Validate that weights sum to 1.0"""
        total = (
            float(attrs.get('skills_weight', 0)) +
            float(attrs.get('experience_weight', 0)) +
            float(attrs.get('location_weight', 0)) +
            float(attrs.get('salary_weight', 0)) +
            float(attrs.get('education_weight', 0))
        )
        if abs(total - 1.0) > 0.01:  # Allow small floating point errors
            raise serializers.ValidationError(
                f"Weights must sum to 1.0, but they sum to {total}"
            )
        return attrs
