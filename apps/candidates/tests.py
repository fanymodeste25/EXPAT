"""
Tests for candidates app
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from .models import Candidate

User = get_user_model()


@pytest.mark.django_db
class TestCandidateAPI:
    """Tests for Candidate API endpoints"""

    def setup_method(self):
        """Set up test client and user"""
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='candidate@test.com',
            username='candidate',
            password='testpass123',
            user_type='candidate'
        )

    def test_create_candidate_profile(self):
        """Test creating a candidate profile"""
        self.client.force_authenticate(user=self.user)

        data = {
            'nationality': 'France',
            'current_country': 'France',
            'title': 'Software Engineer',
            'years_of_experience': 5,
            'skills': ['Python', 'Django', 'React'],
            'desired_countries': ['USA', 'Canada', 'Germany'],
        }

        response = self.client.post('/api/candidates/profiles/', data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert Candidate.objects.filter(user=self.user).exists()

    def test_calculate_profile_completeness(self):
        """Test profile completeness calculation"""
        candidate = Candidate.objects.create(
            user=self.user,
            nationality='France',
            current_country='France',
            title='Software Engineer',
            years_of_experience=5
        )

        completeness = candidate.calculate_profile_completeness()
        assert 0 <= completeness <= 100
