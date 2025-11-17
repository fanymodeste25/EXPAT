"""
Views for jobs app
"""
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Job, Application, SavedJob, JobView
from .serializers import (
    JobSerializer, JobCreateUpdateSerializer, JobListSerializer,
    ApplicationSerializer, ApplicationCreateSerializer, ApplicationUpdateStatusSerializer,
    SavedJobSerializer
)


class JobViewSet(viewsets.ModelViewSet):
    """ViewSet for Job model"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'job_type', 'country', 'experience_level', 'relocation_support', 'visa_sponsorship']
    search_fields = ['title', 'description', 'requirements', 'city']
    ordering_fields = ['created_at', 'published_at', 'salary_min', 'applications_count']

    def get_queryset(self):
        qs = Job.objects.filter(status='active')
        if self.request.user.is_authenticated and self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            try:
                recruiter = Recruiter.objects.get(user=self.request.user)
                qs = Job.objects.filter(recruiter=recruiter)
            except Recruiter.DoesNotExist:
                pass
        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return JobListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return JobCreateUpdateSerializer
        return JobSerializer

    def perform_create(self, serializer):
        from apps.recruiters.models import Recruiter
        recruiter = Recruiter.objects.get(user=self.request.user)

        if not recruiter.can_post_job():
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Monthly job posting limit reached")

        job = serializer.save(recruiter=recruiter)
        recruiter.monthly_job_posts_used += 1
        recruiter.total_jobs_posted += 1
        recruiter.save()

    def retrieve(self, request, *args, **kwargs):
        """Track job view"""
        response = super().retrieve(request, *args, **kwargs)
        job = self.get_object()

        # Create job view record
        JobView.objects.create(
            job=job,
            candidate=getattr(request.user, 'candidate_profile', None) if request.user.is_authenticated else None,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT')
        )

        # Increment views count
        job.views_count += 1
        job.save(update_fields=['views_count'])

        return response

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        """Publish a job"""
        from django.utils import timezone
        job = self.get_object()
        job.status = 'active'
        job.published_at = timezone.now()
        job.save()
        return Response({'status': 'Job published'})

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        """Close a job"""
        job = self.get_object()
        job.status = 'closed'
        job.save()
        return Response({'status': 'Job closed'})


class ApplicationViewSet(viewsets.ModelViewSet):
    """ViewSet for Application model"""
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'job']
    ordering_fields = ['applied_at', 'match_score']

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            from apps.candidates.models import Candidate
            candidate = Candidate.objects.get(user=self.request.user)
            return Application.objects.filter(candidate=candidate)
        elif self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return Application.objects.filter(job__recruiter=recruiter)
        return Application.objects.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        elif self.action == 'update_status':
            return ApplicationUpdateStatusSerializer
        return ApplicationSerializer

    def perform_create(self, serializer):
        from apps.candidates.models import Candidate
        candidate = Candidate.objects.get(user=self.request.user)
        application = serializer.save(candidate=candidate)

        # Increment application count on job
        application.job.applications_count += 1
        application.job.save(update_fields=['applications_count'])

    @action(detail=True, methods=['patch'], permission_classes=[permissions.IsAuthenticated])
    def update_status(self, request, pk=None):
        """Update application status (recruiter only)"""
        application = self.get_object()
        serializer = ApplicationUpdateStatusSerializer(application, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Handle hired status
        if serializer.validated_data.get('status') == 'hired':
            from django.utils import timezone
            application.hired_at = timezone.now()
            application.save()
            application.job.hired_count += 1
            application.job.save()

        return Response(ApplicationSerializer(application).data)


class SavedJobViewSet(viewsets.ModelViewSet):
    """ViewSet for SavedJob model"""
    serializer_class = SavedJobSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            from apps.candidates.models import Candidate
            candidate = Candidate.objects.get(user=self.request.user)
            return SavedJob.objects.filter(candidate=candidate)
        return SavedJob.objects.none()

    def perform_create(self, serializer):
        from apps.candidates.models import Candidate
        candidate = Candidate.objects.get(user=self.request.user)
        serializer.save(candidate=candidate)
