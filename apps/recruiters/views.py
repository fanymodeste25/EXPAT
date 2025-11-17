"""
Views for recruiters app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Recruiter, RecruiterReview
from .serializers import (
    RecruiterSerializer, RecruiterCreateUpdateSerializer, RecruiterListSerializer,
    RecruiterReviewSerializer
)


class IsRecruiter(permissions.BasePermission):
    """Permission class for recruiters only"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == 'recruiter'


class RecruiterViewSet(viewsets.ModelViewSet):
    """ViewSet for Recruiter model"""
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            return Recruiter.objects.filter(user=self.request.user)
        return Recruiter.objects.filter(is_verified=True)

    def get_serializer_class(self):
        if self.action == 'list':
            return RecruiterListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return RecruiterCreateUpdateSerializer
        return RecruiterSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def verify(self, request, pk=None):
        """Verify a recruiter (admin only)"""
        from django.utils import timezone
        recruiter = self.get_object()
        recruiter.is_verified = True
        recruiter.verified_at = timezone.now()
        recruiter.save()
        return Response({'status': 'Recruiter verified'})

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get recruiter statistics"""
        recruiter = self.get_object()
        return Response({
            'total_jobs_posted': recruiter.total_jobs_posted,
            'total_hires': recruiter.total_hires,
            'total_commission_paid': str(recruiter.total_commission_paid),
            'monthly_job_posts_used': recruiter.monthly_job_posts_used,
            'monthly_job_posts_limit': recruiter.monthly_job_posts_limit,
            'monthly_candidate_contacts_used': recruiter.monthly_candidate_contacts_used,
            'monthly_candidate_contacts_limit': recruiter.monthly_candidate_contacts_limit,
        })


class RecruiterReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for RecruiterReview model"""
    serializer_class = RecruiterReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return RecruiterReview.objects.all()

    def perform_create(self, serializer):
        from apps.candidates.models import Candidate
        candidate = Candidate.objects.get(user=self.request.user)
        serializer.save(candidate=candidate)
