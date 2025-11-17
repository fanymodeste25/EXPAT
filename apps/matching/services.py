"""
AI Matching service for candidates and jobs
"""
import numpy as np
from typing import Dict, List, Tuple
from django.db.models import Q
import logging

logger = logging.getLogger(__name__)


class MatchingService:
    """
    Service for matching candidates to jobs using AI/ML techniques
    """

    def __init__(self):
        self.weights = self._get_active_weights()

    def _get_active_weights(self) -> Dict[str, float]:
        """Get active matching weights configuration"""
        from .models import MatchingWeight

        try:
            active_weight = MatchingWeight.objects.filter(is_active=True).first()
            if active_weight:
                return {
                    'skills': float(active_weight.skills_weight),
                    'experience': float(active_weight.experience_weight),
                    'location': float(active_weight.location_weight),
                    'salary': float(active_weight.salary_weight),
                    'education': float(active_weight.education_weight),
                }
        except Exception as e:
            logger.warning(f"Could not load weights: {e}")

        # Default weights
        return {
            'skills': 0.35,
            'experience': 0.25,
            'location': 0.15,
            'salary': 0.15,
            'education': 0.10,
        }

    def calculate_skills_score(self, candidate_skills: List[str], job_required_skills: List[str],
                               job_preferred_skills: List[str] = None) -> Tuple[int, Dict]:
        """
        Calculate skills match score
        Returns: (score, details)
        """
        if not candidate_skills or not job_required_skills:
            return 0, {'matching_skills': [], 'missing_skills': job_required_skills or []}

        # Normalize skills (lowercase, strip)
        candidate_skills_norm = [s.lower().strip() for s in candidate_skills]
        required_skills_norm = [s.lower().strip() for s in job_required_skills]
        preferred_skills_norm = [s.lower().strip() for s in (job_preferred_skills or [])]

        # Find matching skills
        matching_required = [s for s in required_skills_norm if s in candidate_skills_norm]
        matching_preferred = [s for s in preferred_skills_norm if s in candidate_skills_norm]
        missing_required = [s for s in required_skills_norm if s not in candidate_skills_norm]

        # Calculate score
        required_match_rate = len(matching_required) / len(required_skills_norm) if required_skills_norm else 0
        preferred_match_rate = len(matching_preferred) / len(preferred_skills_norm) if preferred_skills_norm else 0

        # Weight: 80% for required, 20% for preferred
        score = int((required_match_rate * 0.8 + preferred_match_rate * 0.2) * 100)

        details = {
            'matching_skills': matching_required + matching_preferred,
            'missing_skills': missing_required,
            'match_rate': f"{len(matching_required)}/{len(required_skills_norm)} required"
        }

        return score, details

    def calculate_experience_score(self, candidate_years: int, job_years: int) -> int:
        """Calculate experience match score"""
        if candidate_years >= job_years:
            # Candidate has enough experience
            if candidate_years <= job_years * 1.5:
                return 100  # Perfect match
            elif candidate_years <= job_years * 2:
                return 90  # Slightly overqualified
            else:
                return 70  # Overqualified
        else:
            # Candidate has less experience
            ratio = candidate_years / job_years if job_years > 0 else 0
            return int(ratio * 100)

    def calculate_location_score(self, candidate_countries: List[str], job_country: str,
                                 relocation_status: str) -> int:
        """Calculate location match score"""
        if not candidate_countries:
            return 50  # Neutral if no preference specified

        # Normalize countries
        candidate_countries_norm = [c.lower().strip() for c in candidate_countries]
        job_country_norm = job_country.lower().strip()

        if job_country_norm in candidate_countries_norm:
            return 100  # Perfect match

        # Consider relocation status
        if relocation_status in ['ready', 'need_visa']:
            return 70  # Open to relocation
        elif relocation_status == 'conditional':
            return 50  # Maybe
        else:
            return 30  # Not a good match

    def calculate_salary_score(self, candidate_min: float, candidate_max: float,
                               job_min: float, job_max: float) -> int:
        """Calculate salary match score"""
        if not all([candidate_min, candidate_max, job_min, job_max]):
            return 70  # Neutral if data missing

        # Check for overlap
        if candidate_max < job_min:
            # Candidate expects less than job offers
            return 100  # Good for employer
        elif candidate_min > job_max:
            # Candidate expects more than job offers
            gap = (candidate_min - job_max) / job_max
            if gap < 0.1:  # Within 10%
                return 70
            elif gap < 0.2:  # Within 20%
                return 50
            else:
                return 20  # Significant gap
        else:
            # Overlap exists
            overlap_min = max(candidate_min, job_min)
            overlap_max = min(candidate_max, job_max)
            overlap_size = overlap_max - overlap_min

            candidate_range = candidate_max - candidate_min
            job_range = job_max - job_min
            avg_range = (candidate_range + job_range) / 2

            if avg_range > 0:
                overlap_ratio = overlap_size / avg_range
                return int(min(100, 80 + overlap_ratio * 20))
            return 80

    def calculate_education_score(self, candidate_education: List[Dict], job_education: str) -> int:
        """Calculate education match score"""
        if not job_education:
            return 100  # No requirement specified

        if not candidate_education:
            return 50  # No education data

        # Education hierarchy
        education_levels = {
            'high_school': 1,
            'associate': 2,
            'bachelor': 3,
            'master': 4,
            'phd': 5,
        }

        # Get highest candidate education
        candidate_highest = max([education_levels.get(edu.get('degree', '').lower(), 0)
                                for edu in candidate_education])

        job_level = education_levels.get(job_education.lower(), 0)

        if candidate_highest >= job_level:
            return 100
        elif candidate_highest == job_level - 1:
            return 70
        else:
            return 40

    def calculate_match(self, candidate, job) -> Dict:
        """
        Calculate overall match between candidate and job
        Returns: Dictionary with scores and details
        """
        # Calculate individual scores
        skills_score, skills_details = self.calculate_skills_score(
            candidate.skills,
            job.required_skills,
            job.preferred_skills
        )

        experience_score = self.calculate_experience_score(
            candidate.years_of_experience,
            job.years_of_experience or 0
        )

        location_score = self.calculate_location_score(
            candidate.desired_countries,
            job.country,
            candidate.relocation_status
        )

        salary_score = self.calculate_salary_score(
            float(candidate.min_salary_expectation or 0),
            float(candidate.max_salary_expectation or 999999),
            float(job.salary_min or 0),
            float(job.salary_max or 999999)
        )

        education_score = self.calculate_education_score(
            [{'degree': edu.degree} for edu in candidate.education.all()],
            job.education_level or ''
        )

        # Calculate weighted overall score
        overall_score = int(
            skills_score * self.weights['skills'] +
            experience_score * self.weights['experience'] +
            location_score * self.weights['location'] +
            salary_score * self.weights['salary'] +
            education_score * self.weights['education']
        )

        return {
            'overall_score': overall_score,
            'skills_score': skills_score,
            'experience_score': experience_score,
            'location_score': location_score,
            'salary_score': salary_score,
            'education_score': education_score,
            'match_explanation': {
                'skills': skills_details,
                'experience': f"Candidate has {candidate.years_of_experience} years, job requires {job.years_of_experience or 0}",
                'location': f"Job in {job.country}, candidate wants {', '.join(candidate.desired_countries[:3])}",
                'salary': f"Salary range matches: {salary_score}%",
                'education': f"Education requirement met: {education_score}%"
            },
            'missing_skills': skills_details['missing_skills'],
            'matching_skills': skills_details['matching_skills']
        }

    def find_matches_for_candidate(self, candidate, min_score: int = 60, limit: int = 20):
        """
        Find matching jobs for a candidate
        """
        from apps.jobs.models import Job
        from .models import JobMatch
        from django.utils import timezone

        # Get active jobs
        jobs = Job.objects.filter(
            status='active',
            expires_at__gt=timezone.now()
        )

        # Filter by desired countries
        if candidate.desired_countries:
            jobs = jobs.filter(country__in=candidate.desired_countries)

        # Filter by visa sponsorship if needed
        if candidate.visa_sponsorship_needed:
            jobs = jobs.filter(visa_sponsorship=True)

        matches = []
        for job in jobs[:100]:  # Limit to avoid overload
            try:
                match_data = self.calculate_match(candidate, job)

                if match_data['overall_score'] >= min_score:
                    # Create or update match
                    match, created = JobMatch.objects.update_or_create(
                        candidate=candidate,
                        job=job,
                        defaults={
                            'overall_score': match_data['overall_score'],
                            'skills_score': match_data['skills_score'],
                            'experience_score': match_data['experience_score'],
                            'location_score': match_data['location_score'],
                            'salary_score': match_data['salary_score'],
                            'education_score': match_data['education_score'],
                            'match_explanation': match_data['match_explanation'],
                            'missing_skills': match_data['missing_skills'],
                            'matching_skills': match_data['matching_skills'],
                        }
                    )
                    matches.append(match)

            except Exception as e:
                logger.error(f"Error matching candidate {candidate.id} with job {job.id}: {e}")
                continue

        # Return top matches
        matches.sort(key=lambda m: m.overall_score, reverse=True)
        return matches[:limit]

    def find_matches_for_job(self, job, min_score: int = 60, limit: int = 20):
        """
        Find matching candidates for a job
        """
        from apps.candidates.models import Candidate
        from .models import JobMatch

        # Get active candidates
        candidates = Candidate.objects.filter(
            is_actively_looking=True,
            is_visible_to_recruiters=True
        )

        # Filter by country
        candidates = candidates.filter(
            Q(desired_countries__contains=[job.country]) |
            Q(relocation_status__in=['ready', 'need_visa'])
        )

        matches = []
        for candidate in candidates[:100]:  # Limit to avoid overload
            try:
                match_data = self.calculate_match(candidate, job)

                if match_data['overall_score'] >= min_score:
                    # Create or update match
                    match, created = JobMatch.objects.update_or_create(
                        candidate=candidate,
                        job=job,
                        defaults={
                            'overall_score': match_data['overall_score'],
                            'skills_score': match_data['skills_score'],
                            'experience_score': match_data['experience_score'],
                            'location_score': match_data['location_score'],
                            'salary_score': match_data['salary_score'],
                            'education_score': match_data['education_score'],
                            'match_explanation': match_data['match_explanation'],
                            'missing_skills': match_data['missing_skills'],
                            'matching_skills': match_data['matching_skills'],
                        }
                    )
                    matches.append(match)

            except Exception as e:
                logger.error(f"Error matching job {job.id} with candidate {candidate.id}: {e}")
                continue

        # Return top matches
        matches.sort(key=lambda m: m.overall_score, reverse=True)
        return matches[:limit]
