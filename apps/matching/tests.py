"""
Tests for matching app
"""
import pytest
from django.contrib.auth import get_user_model
from apps.candidates.models import Candidate
from apps.recruiters.models import Recruiter
from apps.jobs.models import Job
from .services import MatchingService

User = get_user_model()


@pytest.mark.django_db
class TestMatchingService:
    """Tests for Matching Service"""

    def setup_method(self):
        """Set up test data"""
        # Create candidate
        candidate_user = User.objects.create_user(
            email='candidate@test.com',
            username='candidate',
            password='testpass123',
            user_type='candidate'
        )
        self.candidate = Candidate.objects.create(
            user=candidate_user,
            nationality='France',
            current_country='France',
            title='Python Developer',
            years_of_experience=5,
            skills=['Python', 'Django', 'PostgreSQL'],
            desired_countries=['USA', 'Canada']
        )

        # Create recruiter and job
        recruiter_user = User.objects.create_user(
            email='recruiter@test.com',
            username='recruiter',
            password='testpass123',
            user_type='recruiter'
        )
        recruiter = Recruiter.objects.create(
            user=recruiter_user,
            company_name='Tech Corp',
            headquarters_country='USA'
        )
        self.job = Job.objects.create(
            recruiter=recruiter,
            title='Senior Python Developer',
            description='Looking for experienced Python developer',
            requirements='5+ years of Python experience',
            job_type='full_time',
            country='USA',
            required_skills=['Python', 'Django'],
            years_of_experience=5,
            status='active'
        )

        self.matching_service = MatchingService()

    def test_calculate_skills_score(self):
        """Test skills score calculation"""
        score, details = self.matching_service.calculate_skills_score(
            ['Python', 'Django', 'PostgreSQL'],
            ['Python', 'Django'],
            ['PostgreSQL']
        )

        assert score > 80  # Should have high match
        assert 'Python' in details['matching_skills']
        assert 'Django' in details['matching_skills']

    def test_calculate_experience_score(self):
        """Test experience score calculation"""
        score = self.matching_service.calculate_experience_score(5, 5)
        assert score == 100  # Perfect match

        score = self.matching_service.calculate_experience_score(3, 5)
        assert score == 60  # 3/5 = 60%

    def test_calculate_match(self):
        """Test overall match calculation"""
        match_data = self.matching_service.calculate_match(self.candidate, self.job)

        assert 'overall_score' in match_data
        assert 0 <= match_data['overall_score'] <= 100
        assert 'skills_score' in match_data
        assert 'experience_score' in match_data
        assert 'match_explanation' in match_data
