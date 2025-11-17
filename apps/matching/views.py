"""
Views for matching app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import JobMatch, MatchingWeight
from .serializers import JobMatchSerializer, JobMatchUpdateSerializer, MatchingWeightSerializer


class JobMatchViewSet(viewsets.ModelViewSet):
    """ViewSet for JobMatch model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'job']
    ordering_fields = ['-overall_score', '-matched_at']

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            from apps.candidates.models import Candidate
            candidate = Candidate.objects.get(user=self.request.user)
            return JobMatch.objects.filter(candidate=candidate, overall_score__gte=candidate.preferences.minimum_match_score if hasattr(candidate, 'preferences') else 70)
        elif self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return JobMatch.objects.filter(job__recruiter=recruiter)
        return JobMatch.objects.none()

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return JobMatchUpdateSerializer
        return JobMatchSerializer

    @action(detail=True, methods=['post'])
    def mark_interested(self, request, pk=None):
        """Mark candidate as interested in matched job"""
        match = self.get_object()
        match.status = 'interested'
        from django.utils import timezone
        match.responded_at = timezone.now()
        match.save()
        return Response({'status': 'marked as interested'})

    @action(detail=True, methods=['post'])
    def mark_not_interested(self, request, pk=None):
        """Mark candidate as not interested in matched job"""
        match = self.get_object()
        match.status = 'not_interested'
        from django.utils import timezone
        match.responded_at = timezone.now()
        match.save()
        return Response({'status': 'marked as not interested'})


class MatchingWeightViewSet(viewsets.ModelViewSet):
    """ViewSet for MatchingWeight model (Admin only)"""
    queryset = MatchingWeight.objects.all()
    serializer_class = MatchingWeightSerializer
    permission_classes = [permissions.IsAdminUser]

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a weight configuration"""
        weight = self.get_object()
        weight.is_active = True
        weight.save()  # This will deactivate other configurations
        return Response({'status': 'Weight configuration activated'})
