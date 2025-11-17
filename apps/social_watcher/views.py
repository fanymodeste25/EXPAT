"""
Views for social_watcher app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import SocialSource, SocialPost, WatcherLog
from .serializers import (
    SocialSourceSerializer, SocialSourceCreateUpdateSerializer,
    SocialPostSerializer, SocialPostUpdateSerializer, WatcherLogSerializer
)


class SocialSourceViewSet(viewsets.ModelViewSet):
    """ViewSet for SocialSource model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['platform', 'status']

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return SocialSource.objects.filter(recruiter=recruiter)
        return SocialSource.objects.none()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return SocialSourceCreateUpdateSerializer
        return SocialSourceSerializer

    def perform_create(self, serializer):
        from apps.recruiters.models import Recruiter
        recruiter = Recruiter.objects.get(user=self.request.user)
        serializer.save(recruiter=recruiter)

    @action(detail=True, methods=['post'])
    def scan_now(self, request, pk=None):
        """Trigger immediate scan of social source"""
        source = self.get_object()

        # Import here to avoid circular imports
        from .tasks import scan_social_source

        # Trigger async task
        task = scan_social_source.delay(source.id)

        return Response({
            'status': 'Scan initiated',
            'task_id': task.id
        })

    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """Pause monitoring of social source"""
        source = self.get_object()
        source.status = 'paused'
        source.save()
        return Response({'status': 'Source paused'})

    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        """Resume monitoring of social source"""
        source = self.get_object()
        source.status = 'active'
        source.save()
        return Response({'status': 'Source resumed'})


class SocialPostViewSet(viewsets.ModelViewSet):
    """ViewSet for SocialPost model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['platform', 'status', 'is_job_posting']

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return SocialPost.objects.filter(source__recruiter=recruiter)
        return SocialPost.objects.none()

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return SocialPostUpdateSerializer
        return SocialPostSerializer

    @action(detail=True, methods=['post'])
    def import_as_job(self, request, pk=None):
        """Import social post as job"""
        post = self.get_object()

        # Import here to avoid circular imports
        from .tasks import import_post_as_job

        # Trigger async task
        task = import_post_as_job.delay(post.id)

        return Response({
            'status': 'Import initiated',
            'task_id': task.id
        })

    @action(detail=True, methods=['post'])
    def mark_irrelevant(self, request, pk=None):
        """Mark post as not a job posting"""
        from django.utils import timezone
        post = self.get_object()
        post.status = 'irrelevant'
        post.reviewed_at = timezone.now()
        post.save()
        return Response({'status': 'Post marked as irrelevant'})


class WatcherLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for WatcherLog model (read-only)"""
    serializer_class = WatcherLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['level', 'source']

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return WatcherLog.objects.filter(source__recruiter=recruiter)
        return WatcherLog.objects.none()
