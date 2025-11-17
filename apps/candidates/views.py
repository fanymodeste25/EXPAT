"""
Views for candidates app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Candidate, Experience, Education, CandidatePreference
from .serializers import (
    CandidateSerializer, CandidateCreateUpdateSerializer, CandidateListSerializer,
    ExperienceSerializer, EducationSerializer, CandidatePreferenceSerializer
)


class CandidateViewSet(viewsets.ModelViewSet):
    """ViewSet for Candidate model"""
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            return Candidate.objects.filter(user=self.request.user)
        elif self.request.user.user_type == 'recruiter':
            return Candidate.objects.filter(is_visible_to_recruiters=True, is_actively_looking=True)
        return Candidate.objects.none()

    def get_serializer_class(self):
        if self.action == 'list':
            return CandidateListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CandidateCreateUpdateSerializer
        return CandidateSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def calculate_completeness(self, request, pk=None):
        """Calculate profile completeness"""
        candidate = self.get_object()
        completeness = candidate.calculate_profile_completeness()
        return Response({'profile_completeness': completeness})


class ExperienceViewSet(viewsets.ModelViewSet):
    """ViewSet for Experience model"""
    serializer_class = ExperienceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            return Experience.objects.filter(candidate__user=self.request.user)
        return Experience.objects.none()

    def perform_create(self, serializer):
        candidate = Candidate.objects.get(user=self.request.user)
        serializer.save(candidate=candidate)


class EducationViewSet(viewsets.ModelViewSet):
    """ViewSet for Education model"""
    serializer_class = EducationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            return Education.objects.filter(candidate__user=self.request.user)
        return Education.objects.none()

    def perform_create(self, serializer):
        candidate = Candidate.objects.get(user=self.request.user)
        serializer.save(candidate=candidate)


class CandidatePreferenceViewSet(viewsets.ModelViewSet):
    """ViewSet for CandidatePreference model"""
    serializer_class = CandidatePreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'candidate':
            return CandidatePreference.objects.filter(candidate__user=self.request.user)
        return CandidatePreference.objects.none()

    def perform_create(self, serializer):
        candidate = Candidate.objects.get(user=self.request.user)
        serializer.save(candidate=candidate)
